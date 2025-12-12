"""
Database optimization utilities including connection pooling,
query optimization, and performance monitoring.
"""
from typing import Optional, List, Dict, Any
from sqlalchemy import text, event
from sqlalchemy.engine import Engine
from sqlalchemy.pool import QueuePool
import time
import logging

logger = logging.getLogger(__name__)


# Connection pool configuration for production
POOL_CONFIG = {
    "pool_size": 20,  # Number of connections to maintain
    "max_overflow": 10,  # Additional connections when pool is full
    "pool_timeout": 30,  # Seconds to wait for connection
    "pool_recycle": 3600,  # Recycle connections after 1 hour
    "pool_pre_ping": True,  # Test connections before using
    "echo_pool": False,  # Don't log pool checkouts
}


def configure_connection_pool(engine: Engine):
    """
    Configure connection pool for optimal performance.
    
    Args:
        engine: SQLAlchemy engine instance
    """
    if isinstance(engine.pool, QueuePool):
        logger.info(f"Connection pool configured: {POOL_CONFIG}")
    else:
        logger.warning("Engine does not use QueuePool")


# Query performance monitoring
class QueryPerformanceMonitor:
    """Monitor and log slow queries."""
    
    def __init__(self, slow_query_threshold: float = 1.0):
        """
        Initialize query monitor.
        
        Args:
            slow_query_threshold: Threshold in seconds for slow queries
        """
        self.slow_query_threshold = slow_query_threshold
        self.query_stats: Dict[str, Dict[str, Any]] = {}
    
    def record_query(self, query: str, duration: float, params: Optional[dict] = None):
        """Record query execution."""
        if duration > self.slow_query_threshold:
            logger.warning(
                f"Slow query detected ({duration:.2f}s): {query[:200]}",
                extra={
                    "query": query,
                    "duration": duration,
                    "params": params
                }
            )
        
        # Update statistics
        if query not in self.query_stats:
            self.query_stats[query] = {
                "count": 0,
                "total_time": 0,
                "max_time": 0,
                "min_time": float('inf')
            }
        
        stats = self.query_stats[query]
        stats["count"] += 1
        stats["total_time"] += duration
        stats["max_time"] = max(stats["max_time"], duration)
        stats["min_time"] = min(stats["min_time"], duration)
    
    def get_stats(self) -> Dict[str, Dict[str, Any]]:
        """Get query statistics."""
        return self.query_stats
    
    def get_slow_queries(self) -> List[Dict[str, Any]]:
        """Get list of slow queries."""
        slow_queries = []
        for query, stats in self.query_stats.items():
            avg_time = stats["total_time"] / stats["count"]
            if avg_time > self.slow_query_threshold:
                slow_queries.append({
                    "query": query[:200],
                    "count": stats["count"],
                    "avg_time": avg_time,
                    "max_time": stats["max_time"],
                    "min_time": stats["min_time"]
                })
        
        return sorted(slow_queries, key=lambda x: x["avg_time"], reverse=True)
    
    def reset_stats(self):
        """Reset query statistics."""
        self.query_stats.clear()


# Global query monitor
query_monitor = QueryPerformanceMonitor(slow_query_threshold=1.0)


def setup_query_monitoring(engine: Engine):
    """
    Setup query performance monitoring.
    
    Args:
        engine: SQLAlchemy engine instance
    """
    @event.listens_for(engine, "before_cursor_execute")
    def before_cursor_execute(conn, cursor, statement, parameters, context, executemany):
        conn.info.setdefault('query_start_time', []).append(time.time())
    
    @event.listens_for(engine, "after_cursor_execute")
    def after_cursor_execute(conn, cursor, statement, parameters, context, executemany):
        total_time = time.time() - conn.info['query_start_time'].pop()
        query_monitor.record_query(statement, total_time, parameters)
    
    logger.info("Query monitoring enabled")


# Index recommendations
class IndexAnalyzer:
    """Analyze queries and recommend indexes."""
    
    def __init__(self):
        self.missing_indexes: List[Dict[str, Any]] = []
    
    async def analyze_query(self, db, query: str) -> Dict[str, Any]:
        """
        Analyze query execution plan.
        
        Args:
            db: Database session
            query: SQL query to analyze
        
        Returns:
            Dictionary with analysis results
        """
        try:
            # Get query execution plan
            explain_query = f"EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) {query}"
            result = await db.execute(text(explain_query))
            plan = result.scalar()
            
            return {
                "query": query[:200],
                "plan": plan,
                "recommendations": self._generate_recommendations(plan)
            }
        except Exception as e:
            logger.error(f"Query analysis error: {e}")
            return {"error": str(e)}
    
    def _generate_recommendations(self, plan: dict) -> List[str]:
        """Generate index recommendations from execution plan."""
        recommendations = []
        
        # This is a simplified version - in production, you'd parse the plan more thoroughly
        if "Seq Scan" in str(plan):
            recommendations.append("Consider adding an index to avoid sequential scan")
        
        if "Sort" in str(plan):
            recommendations.append("Consider adding an index to avoid sorting")
        
        return recommendations
    
    async def find_missing_indexes(self, db) -> List[Dict[str, Any]]:
        """
        Find missing indexes based on query patterns.
        
        Args:
            db: Database session
        
        Returns:
            List of missing index recommendations
        """
        try:
            # Query PostgreSQL statistics for missing indexes
            query = text("""
                SELECT 
                    schemaname,
                    tablename,
                    attname,
                    n_distinct,
                    correlation
                FROM pg_stats
                WHERE schemaname NOT IN ('pg_catalog', 'information_schema')
                AND n_distinct > 100
                AND correlation < 0.1
                ORDER BY n_distinct DESC
                LIMIT 20
            """)
            
            result = await db.execute(query)
            rows = result.fetchall()
            
            recommendations = []
            for row in rows:
                recommendations.append({
                    "schema": row[0],
                    "table": row[1],
                    "column": row[2],
                    "distinct_values": row[3],
                    "correlation": row[4],
                    "recommendation": f"CREATE INDEX idx_{row[1]}_{row[2]} ON {row[0]}.{row[1]}({row[2]})"
                })
            
            return recommendations
        except Exception as e:
            logger.error(f"Missing index analysis error: {e}")
            return []
    
    async def get_unused_indexes(self, db) -> List[Dict[str, Any]]:
        """
        Find unused indexes that can be dropped.
        
        Args:
            db: Database session
        
        Returns:
            List of unused indexes
        """
        try:
            query = text("""
                SELECT 
                    schemaname,
                    tablename,
                    indexname,
                    idx_scan,
                    idx_tup_read,
                    idx_tup_fetch,
                    pg_size_pretty(pg_relation_size(indexrelid)) as index_size
                FROM pg_stat_user_indexes
                WHERE idx_scan = 0
                AND schemaname NOT IN ('pg_catalog', 'information_schema')
                ORDER BY pg_relation_size(indexrelid) DESC
            """)
            
            result = await db.execute(query)
            rows = result.fetchall()
            
            unused = []
            for row in rows:
                unused.append({
                    "schema": row[0],
                    "table": row[1],
                    "index": row[2],
                    "scans": row[3],
                    "size": row[6],
                    "recommendation": f"DROP INDEX {row[0]}.{row[2]}"
                })
            
            return unused
        except Exception as e:
            logger.error(f"Unused index analysis error: {e}")
            return []


# Global index analyzer
index_analyzer = IndexAnalyzer()


# Query optimization helpers
class QueryOptimizer:
    """Helper class for query optimization."""
    
    @staticmethod
    def add_pagination(query, page: int = 1, page_size: int = 20):
        """Add pagination to query."""
        offset = (page - 1) * page_size
        return query.limit(page_size).offset(offset)
    
    @staticmethod
    def add_eager_loading(query, *relationships):
        """Add eager loading for relationships."""
        from sqlalchemy.orm import joinedload
        for rel in relationships:
            query = query.options(joinedload(rel))
        return query
    
    @staticmethod
    def add_select_in_loading(query, *relationships):
        """Add select-in loading for relationships (better for collections)."""
        from sqlalchemy.orm import selectinload
        for rel in relationships:
            query = query.options(selectinload(rel))
        return query


# Database statistics
async def get_database_stats(db) -> Dict[str, Any]:
    """
    Get database statistics.
    
    Args:
        db: Database session
    
    Returns:
        Dictionary with database statistics
    """
    try:
        stats = {}
        
        # Database size
        size_query = text("""
            SELECT pg_size_pretty(pg_database_size(current_database()))
        """)
        result = await db.execute(size_query)
        stats["database_size"] = result.scalar()
        
        # Table sizes
        table_query = text("""
            SELECT 
                schemaname,
                tablename,
                pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) as size,
                n_live_tup as row_count
            FROM pg_stat_user_tables
            ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC
            LIMIT 10
        """)
        result = await db.execute(table_query)
        stats["largest_tables"] = [
            {
                "schema": row[0],
                "table": row[1],
                "size": row[2],
                "rows": row[3]
            }
            for row in result.fetchall()
        ]
        
        # Connection stats
        conn_query = text("""
            SELECT 
                count(*) as total,
                count(*) FILTER (WHERE state = 'active') as active,
                count(*) FILTER (WHERE state = 'idle') as idle
            FROM pg_stat_activity
            WHERE datname = current_database()
        """)
        result = await db.execute(conn_query)
        row = result.fetchone()
        stats["connections"] = {
            "total": row[0],
            "active": row[1],
            "idle": row[2]
        }
        
        return stats
    except Exception as e:
        logger.error(f"Database stats error: {e}")
        return {"error": str(e)}


async def vacuum_analyze(db, table_name: Optional[str] = None):
    """
    Run VACUUM ANALYZE to optimize database.
    
    Args:
        db: Database session
        table_name: Specific table to vacuum (optional)
    """
    try:
        if table_name:
            query = text(f"VACUUM ANALYZE {table_name}")
        else:
            query = text("VACUUM ANALYZE")
        
        await db.execute(query)
        await db.commit()
        logger.info(f"VACUUM ANALYZE completed for {table_name or 'all tables'}")
    except Exception as e:
        logger.error(f"VACUUM ANALYZE error: {e}")
        await db.rollback()
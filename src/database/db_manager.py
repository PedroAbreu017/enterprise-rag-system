"""
Database Manager - SQLite para Analytics
Gerencia conexão e operações com banco de dados
"""
import sqlite3
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional
import json


class DatabaseManager:
    """Gerenciador de banco de dados SQLite para analytics"""
    
    def __init__(self, db_path: str = "./data/analytics.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._create_tables()
    
    def _get_connection(self):
        """Cria conexão com banco"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def _create_tables(self):
        """Cria tabelas se não existirem"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # Tabela de métricas de queries
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS query_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                session_id TEXT NOT NULL,
                collection TEXT NOT NULL,
                question TEXT NOT NULL,
                question_hash TEXT NOT NULL,
                response_time REAL,
                sources_count INTEGER DEFAULT 0,
                success BOOLEAN DEFAULT 1,
                error_message TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Índices para performance
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_timestamp 
            ON query_metrics(timestamp)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_collection 
            ON query_metrics(collection)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_session 
            ON query_metrics(session_id)
        """)
        
        # Tabela de métricas de sessão
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS session_metrics (
                session_id TEXT PRIMARY KEY,
                collection TEXT NOT NULL,
                messages_count INTEGER DEFAULT 0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                last_activity DATETIME DEFAULT CURRENT_TIMESTAMP,
                duration_seconds INTEGER DEFAULT 0
            )
        """)
        
        conn.commit()
        conn.close()
        
        print("✅ Database initialized: analytics.db")
    
    def log_query(
        self,
        session_id: str,
        collection: str,
        question: str,
        response_time: float = 0.0,
        sources_count: int = 0,
        success: bool = True,
        error_message: str = None
    ) -> int:
        """
        Registra uma query no banco
        
        Returns:
            int: ID do registro inserido
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # Hash da pergunta para privacidade (mas mantém original para debug)
        question_hash = str(hash(question))
        
        cursor.execute("""
            INSERT INTO query_metrics (
                session_id, collection, question, question_hash,
                response_time, sources_count, success, error_message
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            session_id, collection, question, question_hash,
            response_time, sources_count, success, error_message
        ))
        
        query_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        # Atualiza métricas de sessão
        self._update_session_metrics(session_id, collection)
        
        return query_id
    
    def _update_session_metrics(self, session_id: str, collection: str):
        """Atualiza métricas da sessão"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # Verifica se sessão existe
        cursor.execute(
            "SELECT session_id FROM session_metrics WHERE session_id = ?",
            (session_id,)
        )
        
        if cursor.fetchone():
            # Atualiza sessão existente
            cursor.execute("""
                UPDATE session_metrics 
                SET messages_count = messages_count + 1,
                    last_activity = CURRENT_TIMESTAMP,
                    duration_seconds = (
                        CAST((julianday(CURRENT_TIMESTAMP) - julianday(created_at)) * 86400 AS INTEGER)
                    )
                WHERE session_id = ?
            """, (session_id,))
        else:
            # Cria nova sessão
            cursor.execute("""
                INSERT INTO session_metrics (session_id, collection, messages_count)
                VALUES (?, ?, 1)
            """, (session_id, collection))
        
        conn.commit()
        conn.close()
    
    def get_queries_timeline(self, days: int = 30) -> List[Dict]:
        """
        Retorna timeline de queries por dia
        
        Args:
            days: Número de dias para retornar
            
        Returns:
            List[Dict]: [{"date": "2025-10-08", "count": 15}, ...]
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT 
                DATE(timestamp) as date,
                COUNT(*) as count
            FROM query_metrics
            WHERE timestamp >= datetime('now', '-' || ? || ' days')
            GROUP BY DATE(timestamp)
            ORDER BY date ASC
        """, (days,))
        
        results = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return results
    
    def get_templates_usage(self, days: int = 30) -> List[Dict]:
        """
        Retorna distribuição de uso por template
        
        Returns:
            List[Dict]: [{"collection": "healthcare", "count": 45, "percentage": 25.5}, ...]
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT 
                collection,
                COUNT(*) as count,
                ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM query_metrics 
                    WHERE timestamp >= datetime('now', '-' || ? || ' days')), 2) as percentage
            FROM query_metrics
            WHERE timestamp >= datetime('now', '-' || ? || ' days')
            GROUP BY collection
            ORDER BY count DESC
        """, (days, days))
        
        results = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return results
    
    def get_response_times(self, days: int = 30) -> List[Dict]:
        """
        Retorna tempo médio de resposta por dia
        
        Returns:
            List[Dict]: [{"date": "2025-10-08", "avg_time": 1.25}, ...]
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT 
                DATE(timestamp) as date,
                ROUND(AVG(response_time), 2) as avg_time,
                ROUND(MIN(response_time), 2) as min_time,
                ROUND(MAX(response_time), 2) as max_time
            FROM query_metrics
            WHERE timestamp >= datetime('now', '-' || ? || ' days')
              AND response_time > 0
            GROUP BY DATE(timestamp)
            ORDER BY date ASC
        """, (days,))
        
        results = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return results
    
    def get_top_questions(self, limit: int = 10, days: int = 30) -> List[Dict]:
        """
        Retorna perguntas mais frequentes
        
        Returns:
            List[Dict]: [{"question": "Como agendar?", "count": 8}, ...]
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT 
                question,
                COUNT(*) as count,
                collection
            FROM query_metrics
            WHERE timestamp >= datetime('now', '-' || ? || ' days')
            GROUP BY question_hash
            ORDER BY count DESC
            LIMIT ?
        """, (days, limit))
        
        results = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return results
    
    def get_stats_summary(self, days: int = 30) -> Dict:
        """
        Retorna resumo geral de estatísticas
        
        Returns:
            Dict: Estatísticas agregadas
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # Total de queries
        cursor.execute("""
            SELECT COUNT(*) as total_queries
            FROM query_metrics
            WHERE timestamp >= datetime('now', '-' || ? || ' days')
        """, (days,))
        total_queries = cursor.fetchone()['total_queries']
        
        # Queries de hoje
        cursor.execute("""
            SELECT COUNT(*) as today_queries
            FROM query_metrics
            WHERE DATE(timestamp) = DATE('now')
        """)
        today_queries = cursor.fetchone()['today_queries']
        
        # Tempo médio de resposta
        cursor.execute("""
            SELECT ROUND(AVG(response_time), 2) as avg_response_time
            FROM query_metrics
            WHERE timestamp >= datetime('now', '-' || ? || ' days')
              AND response_time > 0
        """, (days,))
        avg_response_time = cursor.fetchone()['avg_response_time'] or 0
        
        # Taxa de sucesso
        cursor.execute("""
            SELECT 
                ROUND(SUM(CASE WHEN success = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) as success_rate
            FROM query_metrics
            WHERE timestamp >= datetime('now', '-' || ? || ' days')
        """, (days,))
        success_rate = cursor.fetchone()['success_rate'] or 100.0
        
        # Sessões ativas
        cursor.execute("""
            SELECT COUNT(DISTINCT session_id) as active_sessions
            FROM query_metrics
            WHERE timestamp >= datetime('now', '-' || ? || ' days')
        """, (days,))
        active_sessions = cursor.fetchone()['active_sessions']
        
        conn.close()
        
        return {
            "total_queries": total_queries,
            "today_queries": today_queries,
            "avg_response_time": avg_response_time,
            "success_rate": success_rate,
            "active_sessions": active_sessions,
            "period_days": days
        }
    
    def cleanup_old_data(self, days: int = 90):
        """Remove dados antigos (opcional para manutenção)"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            DELETE FROM query_metrics
            WHERE timestamp < datetime('now', '-' || ? || ' days')
        """, (days,))
        
        deleted = cursor.rowcount
        conn.commit()
        conn.close()
        
        print(f"🗑️ Removidos {deleted} registros antigos")
        return deleted


# Singleton instance
_db_manager = None

def get_db_manager() -> DatabaseManager:
    """Retorna instância singleton do DatabaseManager"""
    global _db_manager
    if _db_manager is None:
        _db_manager = DatabaseManager()
    return _db_manager
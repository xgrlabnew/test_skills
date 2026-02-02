"""
会话管理器

管理会话历史和持久化
"""

import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional
from dataclasses import dataclass, field, asdict
from uuid import uuid4


@dataclass
class SessionData:
    """会话数据"""
    session_id: str
    messages: List[Dict] = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    last_activity: str = field(default_factory=lambda: datetime.now().isoformat())
    metadata: Dict = field(default_factory=dict)


class SessionManager:
    """
    会话管理器

    负责：
    - 会话的创建、加载、保存、删除
    - 会话历史的持久化
    - 会话查询
    """

    def __init__(self, sessions_dir: str = "./data/sessions"):
        self.sessions_dir = Path(sessions_dir)
        self.sessions_dir.mkdir(parents=True, exist_ok=True)

    def create(self, metadata: Optional[Dict] = None) -> SessionData:
        """
        创建新会话

        Args:
            metadata: 会话元数据

        Returns:
            会话数据
        """
        session = SessionData(
            session_id=str(uuid4()),
            metadata=metadata or {}
        )

        self.save(session)
        return session

    def save(self, session: SessionData):
        """
        保存会话

        Args:
            session: 会话数据
        """
        # 更新活动时间
        session.last_activity = datetime.now().isoformat()

        # 保存到文件
        session_file = self.sessions_dir / f"{session.session_id}.json"
        with open(session_file, 'w', encoding='utf-8') as f:
            json.dump(asdict(session), f, indent=2, ensure_ascii=False)

    def load(self, session_id: str) -> Optional[SessionData]:
        """
        加载会话

        Args:
            session_id: 会话 ID

        Returns:
            会话数据，如果不存在返回 None
        """
        session_file = self.sessions_dir / f"{session_id}.json"

        if not session_file.exists():
            return None

        with open(session_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

        return SessionData(**data)

    def delete(self, session_id: str) -> bool:
        """
        删除会话

        Args:
            session_id: 会话 ID

        Returns:
            是否成功
        """
        session_file = self.sessions_dir / f"{session_id}.json"

        if session_file.exists():
            session_file.unlink()
            return True

        return False

    def list_all(self) -> List[SessionData]:
        """
        列出所有会话

        Returns:
            会话数据列表
        """
        sessions = []

        for session_file in self.sessions_dir.glob("*.json"):
            try:
                with open(session_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    sessions.append(SessionData(**data))
            except:
                continue

        # 按最后活动时间排序
        sessions.sort(key=lambda s: s.last_activity, reverse=True)

        return sessions

    def add_message(
        self,
        session_id: str,
        role: str,
        content: str,
        save: bool = True
    ):
        """
        添加消息到会话

        Args:
            session_id: 会话 ID
            role: 角色 (user/assistant/system)
            content: 消息内容
            save: 是否立即保存
        """
        session = self.load(session_id)
        if session:
            session.messages.append({
                "role": role,
                "content": content,
                "timestamp": datetime.now().isoformat()
            })

            if save:
                self.save(session)

    def clear_messages(self, session_id: str, save: bool = True):
        """
        清空会话消息

        Args:
            session_id: 会话 ID
            save: 是否立即保存
        """
        session = self.load(session_id)
        if session:
            session.messages = []

            if save:
                self.save(session)

    def get_recent_sessions(self, limit: int = 10) -> List[SessionData]:
        """
        获取最近的活动会话

        Args:
            limit: 返回数量限制

        Returns:
            会话列表
        """
        sessions = self.list_all()
        return sessions[:limit]

    def cleanup_old_sessions(self, days: int = 30) -> int:
        """
        清理旧会话

        Args:
            days: 保留天数

        Returns:
            删除的会话数量
        """
        from datetime import timedelta

        cutoff = datetime.now() - timedelta(days=days)
        deleted = 0

        for session in self.list_all():
            last_activity = datetime.fromisoformat(session.last_activity)
            if last_activity < cutoff:
                if self.delete(session.session_id):
                    deleted += 1

        return deleted

    def get_session_stats(self) -> Dict:
        """
        获取会话统计信息

        Returns:
            统计信息字典
        """
        sessions = self.list_all()

        total_messages = sum(len(s.messages) for s in sessions)

        # 计算平均消息数
        avg_messages = total_messages / len(sessions) if sessions else 0

        # 最活跃的会话
        most_active = max(sessions, key=lambda s: len(s.messages)) if sessions else None

        return {
            'total_sessions': len(sessions),
            'total_messages': total_messages,
            'avg_messages_per_session': avg_messages,
            'most_active_session': most_active.session_id if most_active else None,
            'most_active_message_count': len(most_active.messages) if most_active else 0
        }

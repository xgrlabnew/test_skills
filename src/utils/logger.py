"""
日志系统

提供统一的日志配置和管理
"""

import logging
import sys
from pathlib import Path
from logging.handlers import TimedRotatingFileHandler
from typing import Optional


class ColoredFormatter(logging.Formatter):
    """彩色日志格式化器（终端输出）"""

    # ANSI 颜色代码
    COLORS = {
        'DEBUG': '\033[36m',      # 青色
        'INFO': '\033[32m',       # 绿色
        'WARNING': '\033[33m',    # 黄色
        'ERROR': '\033[31m',      # 红色
        'CRITICAL': '\033[35m',   # 紫色
    }
    RESET = '\033[0m'

    def format(self, record):
        # 添加颜色
        levelname = record.levelname
        if levelname in self.COLORS:
            record.levelname = f"{self.COLORS[levelname]}{levelname}{self.RESET}"

        # 格式化消息
        result = super().format(record)

        # 恢复 levelname（避免影响其他处理器）
        record.levelname = levelname

        return result


class LoggerManager:
    """
    日志管理器

    提供统一的日志配置
    """

    _instance: Optional['LoggerManager'] = None
    _initialized = False

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if not self._initialized:
            self.loggers = {}
            self._initialized = True

    def setup(
        self,
        name: str = "app",
        level: str = "INFO",
        log_file: Optional[str] = None,
        console_output: bool = True,
        rotation: str = "1 day",
        retention: str = "30 days"
    ) -> logging.Logger:
        """
        设置日志

        Args:
            name: 日志器名称
            level: 日志级别
            log_file: 日志文件路径
            console_output: 是否输出到控制台
            rotation: 日志轮转间隔
            retention: 日志保留时间

        Returns:
            配置好的日志器
        """
        if name in self.loggers:
            return self.loggers[name]

        logger = logging.getLogger(name)
        logger.setLevel(getattr(logging, level.upper()))
        logger.handlers = []
        logger.propagate = False

        # 日志格式
        file_format = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )

        console_format = ColoredFormatter(
            '%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%H:%M:%S'
        )

        # 控制台处理器
        if console_output:
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(logging.DEBUG)
            console_handler.setFormatter(console_format)
            logger.addHandler(console_handler)

        # 文件处理器（带轮转）
        if log_file:
            log_path = Path(log_file)
            log_path.parent.mkdir(parents=True, exist_ok=True)

            # 解析轮转参数
            when = self._parse_rotation(rotation)
            interval = self._parse_interval(rotation)

            file_handler = TimedRotatingFileHandler(
                log_file,
                when=when,
                interval=interval,
                backupCount=self._parse_retention(retention),
                encoding='utf-8'
            )
            file_handler.setLevel(logging.DEBUG)
            file_handler.setFormatter(file_format)
            logger.addHandler(file_handler)

        self.loggers[name] = logger
        return logger

    def _parse_rotation(self, rotation: str) -> str:
        """解析轮转参数"""
        rotation = rotation.lower()
        if 'h' in rotation or 'hour' in rotation:
            return 'H'
        elif 'd' in rotation or 'day' in rotation:
            return 'D'
        elif 'w' in rotation or 'week' in rotation:
            return 'W'
        else:
            return 'D'  # 默认按天

    def _parse_interval(self, rotation: str) -> int:
        """解析轮转间隔"""
        rotation = rotation.lower()
        if 'h' in rotation or 'hour' in rotation:
            # 提取小时数
            import re
            match = re.search(r'(\d+)', rotation)
            return int(match.group(1)) if match else 1
        else:
            return 1

    def _parse_retention(self, retention: str) -> int:
        """解析保留时间"""
        retention = retention.lower()
        import re

        # 提取数字
        match = re.search(r'(\d+)', retention)
        if match:
            return int(match.group(1))

        return 30  # 默认30天

    def get_logger(self, name: str = "app") -> logging.Logger:
        """
        获取日志器

        Args:
            name: 日志器名称

        Returns:
            日志器实例
        """
        if name not in self.loggers:
            return self.setup(name)

        return self.loggers[name]


# 全局日志管理器实例
_logger_manager = LoggerManager()


def setup_logging(
    level: str = "INFO",
    log_file: Optional[str] = None,
    console_output: bool = True,
    rotation: str = "1 day",
    retention: str = "30 days"
) -> logging.Logger:
    """
    设置应用日志

    Args:
        level: 日志级别
        log_file: 日志文件路径
        console_output: 是否输出到控制台
        rotation: 日志轮转间隔
        retention: 日志保留时间

    Returns:
        配置好的日志器
    """
    return _logger_manager.setup(
        name="app",
        level=level,
        log_file=log_file,
        console_output=console_output,
        rotation=rotation,
        retention=retention
    )


def get_logger(name: str = "app") -> logging.Logger:
    """
    获取日志器

    Args:
        name: 日志器名称

    Returns:
        日志器实例
    """
    return _logger_manager.get_logger(name)

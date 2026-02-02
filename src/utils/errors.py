"""
错误处理和重试机制
"""

import asyncio
from functools import wraps
from typing import Callable, Optional, Type
from logging import getLogger


logger = getLogger(__name__)


class DeepSeekError(Exception):
    """DeepSeek API 错误"""
    pass


class SkillNotFoundError(Exception):
    """技能未找到错误"""
    pass


class SkillExecutionError(Exception):
    """技能执行错误"""
    pass


class ConfigError(Exception):
    """配置错误"""
    pass


def retry(
    max_attempts: int = 3,
    delay: float = 1.0,
    backoff: float = 2.0,
    exceptions: tuple = (Exception,),
    on_retry: Optional[Callable] = None
):
    """
    重试装饰器

    Args:
        max_attempts: 最大尝试次数
        delay: 初始延迟（秒）
        backoff: 退避系数
        exceptions: 需要重试的异常类型
        on_retry: 重试时的回调函数
    """

    def decorator(func: Callable):
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            current_delay = delay

            for attempt in range(1, max_attempts + 1):
                try:
                    return await func(*args, **kwargs)

                except exceptions as e:
                    if attempt == max_attempts:
                        logger.error(f"{func.__name__} failed after {max_attempts} attempts: {e}")
                        raise

                    logger.warning(
                        f"{func.__name__} failed (attempt {attempt}/{max_attempts}): {e}. "
                        f"Retrying in {current_delay}s..."
                    )

                    if on_retry:
                        on_retry(attempt, e)

                    await asyncio.sleep(current_delay)
                    current_delay *= backoff

        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            current_delay = delay

            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)

                except exceptions as e:
                    if attempt == max_attempts:
                        logger.error(f"{func.__name__} failed after {max_attempts} attempts: {e}")
                        raise

                    logger.warning(
                        f"{func.__name__} failed (attempt {attempt}/{max_attempts}): {e}. "
                        f"Retrying in {current_delay}s..."
                    )

                    if on_retry:
                        on_retry(attempt, e)

                    import time
                    time.sleep(current_delay)
                    current_delay *= backoff

        # 根据函数类型返回对应的包装器
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper

    return decorator


def handle_errors(
    default_return=None,
    raise_on_error: bool = False,
    error_message: str = "An error occurred"
):
    """
    错误处理装饰器

    Args:
        default_return: 发生错误时的默认返回值
        raise_on_error: 是否重新抛出异常
        error_message: 错误消息
    """

    def decorator(func: Callable):
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            try:
                return await func(*args, **kwargs)
            except Exception as e:
                logger.error(f"{error_message} in {func.__name__}: {e}")

                if raise_on_error:
                    raise

                return default_return

        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                logger.error(f"{error_message} in {func.__name__}: {e}")

                if raise_on_error:
                    raise

                return default_return

        # 根据函数类型返回对应的包装器
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper

    return decorator


class SafeExecutor:
    """
    安全执行器

    提供安全执行函数的方法，带有错误处理和重试
    """

    def __init__(self, max_retries: int = 3):
        self.max_retries = max_retries

    async def execute_async(
        self,
        func: Callable,
        *args,
        on_error: Optional[Callable] = None,
        **kwargs
    ):
        """
        安全执行异步函数

        Args:
            func: 要执行的函数
            on_error: 错误回调
            *args: 位置参数
            **kwargs: 关键字参数

        Returns:
            函数执行结果，失败返回 None
        """
        try:
            result = await func(*args, **kwargs)
            return result

        except Exception as e:
            logger.error(f"Error executing {func.__name__}: {e}")

            if on_error:
                on_error(e)

            return None

    def execute_sync(
        self,
        func: Callable,
        *args,
        on_error: Optional[Callable] = None,
        **kwargs
    ):
        """
        安全执行同步函数

        Args:
            func: 要执行的函数
            on_error: 错误回调
            *args: 位置参数
            **kwargs: 关键字参数

        Returns:
            函数执行结果，失败返回 None
        """
        try:
            result = func(*args, **kwargs)
            return result

        except Exception as e:
            logger.error(f"Error executing {func.__name__}: {e}")

            if on_error:
                on_error(e)

            return None

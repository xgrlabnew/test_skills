"""
DeepSeek Skills Console - 主程序入口

基于 Claude Code 最佳实践的 Agent Loop 架构
"""

import asyncio
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from src.cli.console import ConsoleInterface
from src.config import Config
from src.utils.logger import setup_logging, get_logger


async def main():
    """主函数"""

    try:
        # 加载配置
        config = Config.load()

        # 验证配置
        if not config.validate():
            print("Configuration validation failed!")
            sys.exit(1)

        # 设置日志
        logger = setup_logging(
            level=config.logging.level,
            log_file=config.logging.file,
            rotation=config.logging.rotation,
            retention=config.logging.retention
        )

        logger.info(f"Starting {config.app.name} v{config.app.version}")

        # 创建并启动控制台
        console = ConsoleInterface(config)
        await console.start()

    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        sys.exit(0)

    except Exception as e:
        logger = get_logger()
        logger.error(f"Fatal error: {e}", exc_info=True)
        print(f"\nFatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    # Windows 下使用 ProactorEventLoop
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

    asyncio.run(main())

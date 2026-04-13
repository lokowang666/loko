#!/usr/bin/env python3
"""
NBA 每日战报推送

用法:
  python main.py            # 生成报告并推送到 Telegram
  python main.py --dry-run  # 仅打印报告，不发送

定时任务示例（每天北京时间 09:00 推送）:
  0 1 * * * cd /path/to/loko && python main.py >> /var/log/nba_report.log 2>&1
  # 注: cron 时区为 UTC，UTC 01:00 = 北京时间 09:00
"""
import argparse
import logging
import sys

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="NBA 每日战报推送")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="仅打印报告内容，不发送 Telegram 消息",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    logger.info("▶ 开始生成 NBA 日报...")

    from formatter import build_report
    try:
        report = build_report()
    except Exception as exc:
        logger.error("生成日报失败: %s", exc, exc_info=True)
        sys.exit(1)

    if args.dry_run:
        print("\n" + "=" * 50)
        print(report)
        print("=" * 50)
        logger.info("Dry-run 模式，未发送消息。")
        return

    from pusher import send_report
    logger.info("▶ 正在推送到 Telegram...")
    try:
        success = send_report(report)
    except ValueError as exc:
        logger.error("%s", exc)
        sys.exit(1)

    if not success:
        logger.error("推送失败，请检查网络或 Token 配置。")
        sys.exit(1)

    logger.info("✓ 推送完成！")


if __name__ == "__main__":
    main()

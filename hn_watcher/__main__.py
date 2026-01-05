#!/usr/bin/env python3
"""
Command-line interface for HN Watcher.
"""

import sys
from typing import Optional

import fire  # type: ignore

from hn_watcher.config import load_config
from hn_watcher.context import HNContextProvider
from hn_watcher.workflow import NewCommentPublisher


def watch_comments(post_id: Optional[int] = None, config_path: str = "") -> None:
    """
    Watch for new comments on a Hacker News post and publish them to RabbitMQ.

    Args:
        post_id: The ID of the Hacker News post (optional, reads from config if not provided)
        config_path: Path to the TOML configuration file
    """
    # Load config to get thread_id if not provided
    config = load_config(config_path)

    if post_id is None:
        post_id = config.get("thread", {}).get("id")
        if post_id is None:
            print("Error: No thread ID specified.")
            print("Either provide it as an argument: python -m hn_watcher <thread_id>")
            print("Or set it in hn_watcher.toml under [thread] id = <thread_id>")
            sys.exit(1)

    # Create a context using the provider
    context = HNContextProvider.get_default_context(config_path)

    # Create the workflow
    watcher = NewCommentPublisher(context)

    try:
        # Run once and exit
        comments = watcher.publish_new_comments(post_id)
        print(f"Found {len(comments)} new comments")

        for comment in comments:
            print(f"  - [{comment.id}] {comment.by}: {(comment.text or '')[:50]}...")
    finally:
        # Clean up resources
        context.close()


if __name__ == "__main__":
    fire.Fire(watch_comments)

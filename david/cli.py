"""Command line interface"""

import sys
import argparse
from dotenv import load_dotenv

from .chat import create_chat_session
from .storage import Storage
from .search import PhraseSearch


def cmd_chat(args):
    """Start a chat session"""
    session = create_chat_session()
    session.run()


def cmd_search(args):
    """Search for phrases"""
    storage = Storage()
    search = PhraseSearch(storage)

    query = " ".join(args.query)
    results = search.search(query, limit=args.limit)

    print(search.format_phrases(results))


def cmd_recent(args):
    """Show recent phrases"""
    storage = Storage()
    search = PhraseSearch(storage)

    results = search.recent(limit=args.limit)

    print(search.format_phrases(results))


def cmd_sessions(args):
    """List all sessions"""
    storage = Storage()
    sessions = storage.get_sessions(limit=args.limit)

    if not sessions:
        print("\nセッションが見つかりませんでした。")
        return

    print(f"\n{len(sessions)}個のセッション：\n")
    print("=" * 70)

    for session in sessions:
        session_id = session.get("session_id", "")[:8]
        start_time = session.get("start_time", "")[:19]
        end_time = session.get("end_time", "")
        phrase_count = session.get("phrase_count", 0)

        status = "進行中" if end_time is None else "完了"
        end_display = "進行中" if end_time is None else end_time[:19]

        print(f"ID: {session_id}")
        print(f"開始: {start_time}")
        print(f"終了: {end_display}")
        print(f"フレーズ数: {phrase_count}")
        print(f"ステータス: {status}")
        print("-" * 70)

    print()


def cmd_session(args):
    """Show details of a specific session"""
    storage = Storage()
    search = PhraseSearch(storage)

    session = storage.get_session(args.session_id)

    if not session:
        print(f"\nセッション {args.session_id[:8]} が見つかりませんでした。")
        return

    # Show session info
    session_id = session.get("session_id", "")[:8]
    start_time = session.get("start_time", "")[:19]
    end_time = session.get("end_time", "")
    phrase_count = session.get("phrase_count", 0)

    print(f"\nセッション {session_id}")
    print("=" * 70)
    print(f"開始: {start_time}")
    print(f"終了: {end_time[:19] if end_time else '進行中'}")
    print(f"フレーズ数: {phrase_count}")
    print()

    # Show phrases from this session
    phrases = search.by_session(args.session_id)
    print(search.format_phrases(phrases))


def main():
    """Main entry point"""
    # Load environment variables
    load_dotenv()

    parser = argparse.ArgumentParser(
        description="David AI - Audio reading assistant",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  david chat                    # Start a conversation
  david search "フレーズ"        # Search for phrases
  david recent 10               # Show 10 most recent phrases
  david sessions                # List all sessions
  david session <id>            # Show session details
        """
    )

    subparsers = parser.add_subparsers(dest="command", help="Commands")

    # Chat command
    parser_chat = subparsers.add_parser("chat", help="Start a conversation")
    parser_chat.set_defaults(func=cmd_chat)

    # Search command
    parser_search = subparsers.add_parser("search", help="Search for phrases")
    parser_search.add_argument("query", nargs="+", help="Search query")
    parser_search.add_argument("-l", "--limit", type=int, default=10, help="Maximum results")
    parser_search.set_defaults(func=cmd_search)

    # Recent command
    parser_recent = subparsers.add_parser("recent", help="Show recent phrases")
    parser_recent.add_argument("limit", nargs="?", type=int, default=10, help="Number of phrases to show")
    parser_recent.set_defaults(func=cmd_recent)

    # Sessions command
    parser_sessions = subparsers.add_parser("sessions", help="List all sessions")
    parser_sessions.add_argument("-l", "--limit", type=int, default=20, help="Maximum sessions to show")
    parser_sessions.set_defaults(func=cmd_sessions)

    # Session command
    parser_session = subparsers.add_parser("session", help="Show session details")
    parser_session.add_argument("session_id", help="Session ID")
    parser_session.set_defaults(func=cmd_session)

    # Parse arguments
    args = parser.parse_args()

    # If no command specified, show help
    if not args.command:
        parser.print_help()
        sys.exit(1)

    # Execute command
    try:
        args.func(args)
    except KeyboardInterrupt:
        print("\n")
        sys.exit(0)
    except Exception as e:
        print(f"\nエラー: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

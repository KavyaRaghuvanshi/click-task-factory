#!/usr/bin/env python3
"""
Click Task Factory — Main Pipeline Entry Point

Generates 5 Harbor-compliant task packages for the pallets/click repository.

Usage:
    python run_pipeline.py --repo ../click --commit 8.1.8
    python run_pipeline.py --repo ../click  # uses default tag
"""

import argparse
import os
import sys
import time

from pipeline.analyzer import RepoAnalyzer
from pipeline.feature_generator import get_all_features
from pipeline.packager import Packager


def main():
    parser = argparse.ArgumentParser(
        description="Click Task Factory — Generate coding task packages for AI evaluation"
    )
    parser.add_argument(
        "--repo",
        default=os.path.join(os.path.dirname(__file__), "..", "click"),
        help="Path to the pallets/click repository clone",
    )
    parser.add_argument(
        "--commit",
        default="8.1.8",
        help="Git tag or commit to use as base (default: 8.1.8)",
    )
    parser.add_argument(
        "--output",
        default=os.path.join(os.path.dirname(__file__), "output"),
        help="Output directory for task packages",
    )
    parser.add_argument(
        "--tasks",
        type=int,
        default=5,
        help="Number of tasks to generate (default: 5)",
    )
    args = parser.parse_args()

    print("=" * 60)
    print("🏭 Click Task Factory — Innodata AI Hackathon (Track 1)")
    print("=" * 60)
    print()

    # Step 1: Analyze repository
    print("📊 Step 1: Analyzing repository...")
    analyzer = RepoAnalyzer(args.repo, args.commit)
    info = analyzer.analyze()
    base_commit = info["base_commit"]
    print(f"   Repository: {info['repository']}")
    print(f"   Base Commit: {base_commit}")
    print(f"   Source Modules: {len(info['source_modules'])}")
    print(f"   Test Files: {len(info['test_files'])}")
    print(f"   Existing Types: {info['existing_types']}")
    print(f"   Existing Decorators: {len(info['existing_decorators'])}")
    print()

    # Step 2: Run baseline tests
    print("🧪 Step 2: Verifying baseline tests...")
    passed, failed, test_ids = analyzer.run_existing_tests()
    print(f"   Passed: {passed}, Failed: {failed}, Total test IDs: {len(test_ids)}")
    if failed > 0:
        print(f"   ⚠️  {failed} tests failed (expected for pager tests on Windows)")
    print()

    # Step 3: Generate features
    print("💡 Step 3: Generating feature specifications...")
    features = get_all_features()[:args.tasks]
    for f in features:
        print(f"   • {f.task_id}: {f.title}")
    print()

    # Step 4: Package tasks
    print("📦 Step 4: Packaging task packages...")
    packager = Packager(
        repo_path=args.repo,
        base_commit=base_commit,
        output_dir=args.output,
        existing_test_ids=test_ids,
    )

    start_time = time.time()
    task_dirs = []
    for feature in features:
        try:
            task_dir = packager.package_task(feature)
            task_dirs.append(task_dir)
        except Exception as e:
            print(f"  ❌ Failed: {feature.task_id} — {e}")
            import traceback
            traceback.print_exc()

    elapsed = time.time() - start_time
    print()

    # Step 5: Summary
    print("=" * 60)
    print(f"✅ Pipeline Complete — {len(task_dirs)}/{len(features)} tasks generated")
    print(f"   Time: {elapsed:.1f}s")
    print(f"   Output: {os.path.abspath(args.output)}")
    print()
    print("📋 Generated Task Packages:")
    for td in task_dirs:
        print(f"   📁 {os.path.basename(td)}/")
        for item in sorted(os.listdir(td)):
            full = os.path.join(td, item)
            if os.path.isdir(full):
                print(f"      📂 {item}/")
                for sub in sorted(os.listdir(full)):
                    print(f"         📄 {sub}")
            else:
                print(f"      📄 {item}")
    print()
    print("🔍 Next: Validate with Harbor")
    print("   harbor run -p output/task_001 -a nop -k 1 -o validation/nop_001 --no-delete -y")
    print("   harbor run -p output/task_001 -a oracle -k 1 -o validation/oracle_001 --no-delete -y")


if __name__ == "__main__":
    main()

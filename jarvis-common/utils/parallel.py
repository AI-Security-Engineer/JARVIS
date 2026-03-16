"""
Parallel Execution Utilities
Helpers for parallel processing with error handling.

This module provides parallel execution utilities following JARVIS rules:
modular, reusable, portable.

Author: JARVIS AI Agent
Date: 2026-01-01
Compliance: JARVIS MCP Harness Rules
"""

from typing import Callable, List, Any, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass

# Import jarvis-common components
from jarvis_common import JarvisLogger, ErrorHandler


@dataclass
class ParallelResult:
    """Result from parallel execution."""
    item: Any
    result: Any = None
    error: Optional[Exception] = None
    success: bool = False


def run_parallel(
    items: List[Any],
    worker_fn: Callable[[Any], Any],
    max_workers: int = 30,
    on_result: Optional[Callable[[Any, Any], None]] = None,
    on_error: Optional[Callable[[Any, Exception], None]] = None,
    logger: Optional[JarvisLogger] = None
) -> List[ParallelResult]:
    """
    Run function in parallel on list of items.

    This function:
    - Executes worker_fn on each item in parallel
    - Handles errors gracefully
    - Calls callbacks for results/errors
    - Returns list of results

    Args:
        items: List of items to process
        worker_fn: Function to execute on each item (takes item, returns result)
        max_workers: Maximum number of parallel workers
        on_result: Optional callback for successful results (item, result)
        on_error: Optional callback for errors (item, error)
        logger: Optional logger instance

    Returns:
        List of ParallelResult objects

    Example:
        def process_repo(repo):
            return analyze_repo(repo)

        results = run_parallel(
            repos,
            process_repo,
            max_workers=30,
            on_result=lambda repo, result: print(f"Processed {repo}"),
            on_error=lambda repo, error: print(f"Error on {repo}: {error}")
        )
    """
    logger = logger or JarvisLogger(context_name="parallel-executor")
    error_handler = ErrorHandler(logger=logger)

    results = []

    with error_handler.handle("run_parallel"):
        logger.info("run_parallel",
                   f"Starting parallel execution: {len(items)} items, {max_workers} workers")

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all tasks
            future_to_item = {
                executor.submit(worker_fn, item): item
                for item in items
            }

            # Process completed futures
            for future in as_completed(future_to_item):
                item = future_to_item[future]
                result = ParallelResult(item=item)

                try:
                    result.result = future.result()
                    result.success = True

                    if on_result:
                        on_result(item, result.result)

                except Exception as e:
                    result.error = e
                    result.success = False

                    if on_error:
                        on_error(item, e)
                    else:
                        logger.error("run_parallel",
                                    f"Error processing item: {item}",
                                    {"error": str(e)})

                results.append(result)

        successful = sum(1 for r in results if r.success)
        failed = len(results) - successful

        logger.info("run_parallel",
                   f"Parallel execution complete: {successful} successful, {failed} failed")

        return results

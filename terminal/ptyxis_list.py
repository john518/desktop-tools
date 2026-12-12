#!/usr/bin/env python3
"""Ptyxis Active Workspace Inspector.

This script identifies all running Ptyxis terminal windows and tabs by inspecting
the system process tree. It extracts the process ID, the active shell name, and
the exact, real-time working directory of each open terminal pane straight from
the Linux kernel filesystem (/proc).
"""

# /// script
# dependencies = [
#     "psutil",
# ]
# ///

import os
import psutil

def list_ptyxis_tabs():
    """Scan active user processes to locate and display open Ptyxis workspace configurations."""
    print(f"{'TAB PROCESS / SHELL':<25} {'CURRENT WORKING DIRECTORY'}")
    print("-" * 70)

    ptyxis_pids = []

    # Step 1: Locate the running core Ptyxis processes
    for proc in psutil.process_iter(['pid', 'name']):
        try:
            if 'ptyxis' in proc.info['name'].lower():
                ptyxis_pids.append(proc.info['pid'])
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    if not ptyxis_pids:
        print("Ptyxis terminal is not currently running.")
        return

    # Step 2: Look for user shell sessions parented by Ptyxis
    found_tabs = False
    for proc in psutil.process_iter(['pid', 'name', 'ppid']):
        try:
            # Check if this process belongs to a parent Ptyxis process
            if proc.info['ppid'] in ptyxis_pids:
                pid = proc.info['pid']
                name = proc.info['name']

                # Fetch the exact, active working directory straight from the kernel
                # This updates live even if you change directories with 'cd' inside the tab!
                cwd = os.readlink(f"/proc/{pid}/cwd")

                print(f"{name:<25} {cwd}")
                found_tabs = True

        except (psutil.NoSuchProcess, psutil.AccessDenied, FileNotFoundError):
            # Safe ignore if a tab closed mid-scan or permission dropped
            continue

    if not found_tabs:
        print("Ptyxis is running, but no active shell tabs were found.")

if __name__ == "__main__":
    list_ptyxis_tabs()

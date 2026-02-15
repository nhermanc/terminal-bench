#!/bin/bash
set -e

# Oracle solution for: hello-world
# This script creates the required hello.txt file with exact content.

echo "Creating /app/hello.txt..."

# Create the file with exact content (no trailing newline)
printf 'Hello, Terminal-Bench!\nThis is a test file created by the AI agent.\nThe quick brown fox jumps over the lazy dog.' > /app/hello.txt

echo "Oracle solution complete."
echo "File created at /app/hello.txt"

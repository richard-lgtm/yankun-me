import os
import re
import difflib
from pathlib import Path

def find_best_match(file_path, all_files):
    """Find the best match for a file path from a list of available files."""
    # Extract the filename without the path
    filename = os.path.basename(file_path)

    # Get the base part of the filename (before any parameters)
    base_filename = filename.split('?')[0]

    # Extract just the filenames from all_files
    all_filenames = [os.path.basename(f) for f in all_files]

    # First try to find an exact match for the base filename
    exact_matches = [f for f in all_files if os.path.basename(f).split('?')[0] == base_filename]
    if exact_matches:
        return exact_matches[0]

    # If no exact match, use difflib to find the closest match
    matches = difflib.get_close_matches(base_filename, all_filenames, n=1, cutoff=0.6)
    if matches:
        # Find the full path that corresponds to this filename
        for f in all_files:
            if os.path.basename(f) == matches[0]:
                return f

    return None

def fix_resource_links(html_file, portfolio_dir):
    """Fix resource links in an HTML file."""
    print(f"Processing {html_file}...")

    # Read the HTML file
    with open(html_file, 'r', encoding='utf-8') as f:
        content = f.read()

    # Get all files in the portfolio directory
    all_files = []
    for root, dirs, files in os.walk(portfolio_dir):
        for file in files:
            all_files.append(os.path.join(root, file))

    # Convert all paths to use forward slashes for consistency
    all_files = [f.replace('\\', '/') for f in all_files]

    # Regular expression to find myportfolio links
    pattern = r'(myportfolio/e8cbbe5c-9a5b-4ac0-955f-db9812ebf6fc/[^"\'\s\?]+)(\?[^"\'\s]+)?'

    # Keep track of replacements
    replacements = {}

    # Find all matches
    matches = re.finditer(pattern, content)
    for match in matches:
        full_match = match.group(0)
        file_path = match.group(1)
        query_params = match.group(2) or ''

        # Skip if we've already processed this path
        if file_path in replacements:
            continue

        # Check if the file exists
        if not os.path.exists(file_path):
            # Find the best match
            best_match = find_best_match(file_path, all_files)
            if best_match:
                # Store the replacement
                replacements[file_path] = best_match
                print(f"  Replacing {file_path} with {best_match}")
            else:
                print(f"  No match found for {file_path}")

    # Apply all replacements
    new_content = content
    for old_path, new_path in replacements.items():
        # Make the new path relative to the HTML file location
        rel_path = os.path.relpath(new_path, os.path.dirname(html_file))
        rel_path = rel_path.replace('\\', '/')

        # Replace all occurrences of the old path
        new_content = new_content.replace(old_path, rel_path)

    # Write the updated content back to the file if changes were made
    if new_content != content:
        with open(html_file, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"  Updated {html_file}")
    else:
        print(f"  No changes needed for {html_file}")

def main():
    # Get the current directory
    current_dir = os.getcwd()

    # Find all HTML files
    html_files = []
    for root, dirs, files in os.walk(current_dir):
        for file in files:
            if file.endswith('.html'):
                html_files.append(os.path.join(root, file))

    # Portfolio directory
    portfolio_dir = os.path.join(current_dir, 'myportfolio')

    # Process each HTML file
    for html_file in html_files:
        fix_resource_links(html_file, portfolio_dir)

if __name__ == "__main__":
    main()

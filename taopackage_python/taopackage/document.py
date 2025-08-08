#!/usr/bin/env python3
"""Scrit used to generate all documentations in the /docs directory.
Prepends metadata and generates documentation for Python scripts translated from Perl."""
__all__ = []
__author__ = "Zerui Ma <jerryma@smu.edu>"
__date__ = "07-31-2025"
__version__ = "2.0.0"

__credits__ = """
Peng Tao, for the TAO package and tasking me to translate the package from PERL into Python.
Larry Wall, for the first postmodern computer language.
Guido van Rossum, for an excellent programming language.
"""

import os
import subprocess
import datetime
import sys
from pydoc import render_doc, TextDoc, writedoc

# Directories
PROJECT_ROOT = '/Users/zma/Documents/GitHub/TAO_LLM/'
# PROJECT_ROOT = os.getenv('PROJECT_ROOT')
PYTHON_PACKAGE_DIR = os.path.join(PROJECT_ROOT, "taopackage_python", "taopackage")
PERL_SCRIPT_DIR = os.path.join(PROJECT_ROOT, "taopackage", "scripts")
DOC_OUTPUT_DIR = os.path.join(PROJECT_ROOT, "taopackage_python", "docs")

# Header template to prepend
HEADER_TEMPLATE = '''#!/usr/bin/env python3
"""{perldoc}"""
__all__ = []
__author__ = "Zerui Ma <jerryma@smu.edu>"
__date__ = "{date}"
__version__ = "2.0.0"

__credits__ = \"\"\"
Peng Tao, for the TAO package and tasking me to translate the package from PERL into Python.
Larry Wall, for the first postmodern computer language.
Guido van Rossum, for an excellent programming language.
\"\"\"

'''

# Markdown doc renderer
class MDDoc(TextDoc):
    def bold(self, text: str) -> str:
        return f"**{text}**"

# Prepend header to Python script
def prepend_metadata(py_file_path, perldoc):
    with open(py_file_path, 'r') as f:
        original_code = f.read()

    # if original_code.startswith("#!/usr/bin/env python3"):
    #     print(f"Skipping (already has header): {py_file_path}")
    #     return

    header = HEADER_TEMPLATE.format(
        perldoc=perldoc,
        date=datetime.datetime.now().strftime('%m-%d-%Y')
    )

    with open(py_file_path, 'w') as f:
        f.write(header + '\n' + original_code)
    print(f"Prepended header to: {py_file_path}")

# Write Markdown doc
def write_pydoc_text(module_name, output_dir):
    doc = render_doc(module_name, renderer=MDDoc())
    out_file = os.path.join(output_dir, f"{module_name.split('.')[-1]}.md")
    with open(out_file, "w") as f:
        f.write(doc)
    print(f"Written Markdown documentation: {out_file}")

# Write HTML doc
def write_pydoc_html(module_name, output_dir):
    writedoc(module_name)
    html_file = f"{module_name.split('.')[-1]}.html"
    if os.path.exists(html_file):
        os.rename(html_file, os.path.join(output_dir, html_file))
        print(f"Written HTML documentation: {os.path.join(output_dir, html_file)}")
    else:
        print(f"Failed to generate HTML for {module_name}")

# Main logic
def process_all_scripts():
    os.makedirs(DOC_OUTPUT_DIR, exist_ok=True)

    # Make sure the parent dir is importable
    sys.path.insert(0, os.path.join(PROJECT_ROOT, "taopackage_python"))

    for filename in os.listdir(PYTHON_PACKAGE_DIR):
        if filename.endswith(".py") and filename != "__init__.py":
            py_path = os.path.join(PYTHON_PACKAGE_DIR, filename)
            perl_path = os.path.join(PERL_SCRIPT_DIR, filename.replace(".py", ".pl"))
            print('Perl: ', perl_path)
            # Step 1: Extract perldoc and prepend metadata
            if not os.path.exists(perl_path):
                print(f"[warn] Perl file not found: {perl_path}")
                perldoc = "Original Perl documentation not found."
            else:
                perldoc = subprocess.run(["perldoc", perl_path], capture_output=True).stdout.decode('utf-8')

            if perldoc is None: print ('PerlDoc failed')
            prepend_metadata(py_path, perldoc)

            # Step 2: Import as taopackage.module
            module_name = f"taopackage.{filename[:-3]}"
            try:
                __import__(module_name)
                write_pydoc_text(module_name, DOC_OUTPUT_DIR)
                write_pydoc_html(module_name, DOC_OUTPUT_DIR)
            except Exception as e:
                print(f"Error processing {filename}: {e}")

def generate_all_docs():
    """Generate markdown and HTML documentation for all Python files in the package directory."""
    # Create output directory if it doesn't exist
    os.makedirs(DOC_OUTPUT_DIR, exist_ok=True)

    # Add package directory to Python path for importing
    package_parent = os.path.dirname(PYTHON_PACKAGE_DIR)
    if package_parent not in sys.path:
        sys.path.insert(0, package_parent)

    # Process each Python file
    for filename in os.listdir(PYTHON_PACKAGE_DIR):
        if filename.endswith(".py") and filename != "__init__.py":
            module_name = f"taopackage.{filename[:-3]}"
            print(f"\nProcessing {module_name}...")
            
            try:
                # Import the module
                module = __import__(module_name, fromlist=[''])
                
                try:
                    # Generate Markdown doc
                    write_pydoc_text(module_name, DOC_OUTPUT_DIR)
                except Exception as md_err:
                    print(f"Error generating Markdown for {module_name}: {md_err}")
                
                try:
                    # Generate HTML doc
                    # Change to output directory before generating HTML
                    original_dir = os.getcwd()
                    os.chdir(DOC_OUTPUT_DIR)
                    write_pydoc_html(module_name, DOC_OUTPUT_DIR)
                    os.chdir(original_dir)
                except Exception as html_err:
                    print(f"Error generating HTML for {module_name}: {html_err}")
                    
                print(f"Successfully processed {filename}")
                
            except ImportError as imp_err:
                print(f"Error importing {module_name}: {imp_err}")
            except Exception as e:
                print(f"Unexpected error processing {module_name}: {e}")
                
if __name__ == "__main__":
    generate_all_docs()
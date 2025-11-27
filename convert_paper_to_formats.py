"""
Script to convert the research paper from Markdown to PDF and Word formats
Requires: pandoc, python-docx, markdown, weasyprint or reportlab
"""

import subprocess
import sys
import os

def check_pandoc():
    """Check if pandoc is installed"""
    try:
        result = subprocess.run(['pandoc', '--version'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✓ Pandoc is installed")
            return True
    except FileNotFoundError:
        print("✗ Pandoc is not installed")
        print("  Install from: https://pandoc.org/installing.html")
        return False

def convert_to_pdf_pandoc(input_file, output_file):
    """Convert markdown to PDF using pandoc"""
    try:
        cmd = [
            'pandoc',
            input_file,
            '-o', output_file,
            '--pdf-engine=xelatex',
            '-V', 'geometry:margin=1in',
            '-V', 'fontsize=11pt',
            '-V', 'linestretch=1.5',
            '--toc',
            '--toc-depth=3',
            '--number-sections'
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            print(f"✓ PDF created: {output_file}")
            return True
        else:
            print(f"✗ PDF conversion failed: {result.stderr}")
            return False
    except Exception as e:
        print(f"✗ Error creating PDF: {e}")
        return False

def convert_to_docx_pandoc(input_file, output_file):
    """Convert markdown to Word using pandoc"""
    try:
        cmd = [
            'pandoc',
            input_file,
            '-o', output_file,
            '--toc',
            '--toc-depth=3',
            '--number-sections',
            '-V', 'fontsize=11pt'
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            print(f"✓ Word document created: {output_file}")
            return True
        else:
            print(f"✗ Word conversion failed: {result.stderr}")
            return False
    except Exception as e:
        print(f"✗ Error creating Word document: {e}")
        return False

def main():
    """Main conversion function"""
    print("=" * 60)
    print("Research Paper Format Converter")
    print("=" * 60)
    print()
    
    input_file = "RESEARCH_PAPER_EXTENDED.md"
    
    if not os.path.exists(input_file):
        print(f"✗ Input file not found: {input_file}")
        return
    
    print(f"Input file: {input_file}")
    print()
    
    # Check for pandoc
    if not check_pandoc():
        print()
        print("Please install pandoc to convert the paper.")
        print("Alternative: Use online converters like:")
        print("  - https://pandoc.org/try/")
        print("  - https://www.markdowntopdf.com/")
        return
    
    print()
    print("Converting to formats...")
    print()
    
    # Convert to PDF
    pdf_output = "RESEARCH_PAPER_SKILLFORGE.pdf"
    convert_to_pdf_pandoc(input_file, pdf_output)
    
    # Convert to Word
    docx_output = "RESEARCH_PAPER_SKILLFORGE.docx"
    convert_to_docx_pandoc(input_file, docx_output)
    
    print()
    print("=" * 60)
    print("Conversion Complete!")
    print("=" * 60)
    print()
    print("Generated files:")
    if os.path.exists(pdf_output):
        size_mb = os.path.getsize(pdf_output) / (1024 * 1024)
        print(f"  📄 {pdf_output} ({size_mb:.2f} MB)")
    if os.path.exists(docx_output):
        size_mb = os.path.getsize(docx_output) / (1024 * 1024)
        print(f"  📄 {docx_output} ({size_mb:.2f} MB)")
    print()

if __name__ == "__main__":
    main()

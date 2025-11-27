"""
Simple converter for research paper to PDF and Word
Uses Python libraries: markdown2, python-docx, reportlab
"""

import os
import sys

def install_requirements():
    """Install required packages"""
    packages = ['markdown2', 'python-docx', 'reportlab']
    
    print("Installing required packages...")
    for package in packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"✓ {package} already installed")
        except ImportError:
            print(f"Installing {package}...")
            os.system(f'pip install {package}')

def convert_to_docx():
    """Convert markdown to Word document"""
    try:
        from docx import Document
        from docx.shared import Inches, Pt, RGBColor
        from docx.enum.text import WD_ALIGN_PARAGRAPH
        
        print("\nConverting to Word format...")
        
        # Read markdown file
        with open('RESEARCH_PAPER_EXTENDED.md', 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Create Word document
        doc = Document()
        
        # Set document properties
        section = doc.sections[0]
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)
        
        # Process content line by line
        lines = content.split('\n')
        
        for line in lines:
            line = line.strip()
            
            if not line:
                continue
            
            # Title (# )
            if line.startswith('# ') and not line.startswith('## '):
                title = line.replace('# ', '')
                p = doc.add_heading(title, level=1)
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            
            # Heading 2 (## )
            elif line.startswith('## ') and not line.startswith('### '):
                heading = line.replace('## ', '')
                doc.add_heading(heading, level=2)
            
            # Heading 3 (### )
            elif line.startswith('### ') and not line.startswith('#### '):
                heading = line.replace('### ', '')
                doc.add_heading(heading, level=3)
            
            # Heading 4 (#### )
            elif line.startswith('#### '):
                heading = line.replace('#### ', '')
                doc.add_heading(heading, level=4)
            
            # Code block markers
            elif line.startswith('```'):
                continue
            
            # Horizontal rule
            elif line.startswith('---'):
                doc.add_paragraph('_' * 60)
            
            # Bullet points
            elif line.startswith('- ') or line.startswith('* '):
                text = line[2:]
                doc.add_paragraph(text, style='List Bullet')
            
            # Numbered lists
            elif line[0].isdigit() and '. ' in line:
                text = line.split('. ', 1)[1]
                doc.add_paragraph(text, style='List Number')
            
            # Bold text (**text**)
            elif '**' in line:
                p = doc.add_paragraph()
                parts = line.split('**')
                for i, part in enumerate(parts):
                    if i % 2 == 0:
                        p.add_run(part)
                    else:
                        p.add_run(part).bold = True
            
            # Regular paragraph
            else:
                doc.add_paragraph(line)
        
        # Save document
        output_file = 'RESEARCH_PAPER_SKILLFORGE.docx'
        doc.save(output_file)
        
        size_mb = os.path.getsize(output_file) / (1024 * 1024)
        print(f"✓ Word document created: {output_file} ({size_mb:.2f} MB)")
        return True
        
    except Exception as e:
        print(f"✗ Error creating Word document: {e}")
        return False

def convert_to_pdf():
    """Convert markdown to PDF"""
    try:
        from reportlab.lib.pagesizes import letter, A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import inch
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
        from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
        
        print("\nConverting to PDF format...")
        
        # Read markdown file
        with open('RESEARCH_PAPER_EXTENDED.md', 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Create PDF
        output_file = 'RESEARCH_PAPER_SKILLFORGE.pdf'
        doc = SimpleDocTemplate(
            output_file,
            pagesize=letter,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=18
        )
        
        # Container for PDF elements
        story = []
        
        # Styles
        styles = getSampleStyleSheet()
        styles.add(ParagraphStyle(
            name='Justify',
            alignment=TA_JUSTIFY,
            fontSize=11,
            leading=14
        ))
        
        # Process content
        lines = content.split('\n')
        
        for line in lines:
            line = line.strip()
            
            if not line:
                story.append(Spacer(1, 0.2*inch))
                continue
            
            # Title
            if line.startswith('# ') and not line.startswith('## '):
                title = line.replace('# ', '')
                p = Paragraph(f"<b>{title}</b>", styles['Title'])
                story.append(p)
                story.append(Spacer(1, 0.3*inch))
            
            # Heading 2
            elif line.startswith('## '):
                heading = line.replace('## ', '')
                p = Paragraph(f"<b>{heading}</b>", styles['Heading1'])
                story.append(p)
                story.append(Spacer(1, 0.2*inch))
            
            # Heading 3
            elif line.startswith('### '):
                heading = line.replace('### ', '')
                p = Paragraph(f"<b>{heading}</b>", styles['Heading2'])
                story.append(p)
                story.append(Spacer(1, 0.1*inch))
            
            # Code blocks
            elif line.startswith('```'):
                continue
            
            # Horizontal rule
            elif line.startswith('---'):
                story.append(Spacer(1, 0.2*inch))
                story.append(PageBreak())
            
            # Regular text
            else:
                # Clean up markdown formatting
                text = line.replace('**', '<b>').replace('**', '</b>')
                text = text.replace('*', '<i>').replace('*', '</i>')
                
                p = Paragraph(text, styles['Justify'])
                story.append(p)
                story.append(Spacer(1, 0.1*inch))
        
        # Build PDF
        doc.build(story)
        
        size_mb = os.path.getsize(output_file) / (1024 * 1024)
        print(f"✓ PDF created: {output_file} ({size_mb:.2f} MB)")
        return True
        
    except Exception as e:
        print(f"✗ Error creating PDF: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main function"""
    print("=" * 70)
    print("SkillForge Research Paper Converter")
    print("=" * 70)
    print()
    
    # Check if input file exists
    if not os.path.exists('RESEARCH_PAPER_EXTENDED.md'):
        print("✗ Input file not found: RESEARCH_PAPER_EXTENDED.md")
        return
    
    print("Input file: RESEARCH_PAPER_EXTENDED.md")
    print()
    
    # Install requirements
    install_requirements()
    print()
    
    # Convert to formats
    print("Starting conversions...")
    print()
    
    word_success = convert_to_docx()
    pdf_success = convert_to_pdf()
    
    print()
    print("=" * 70)
    print("Conversion Summary")
    print("=" * 70)
    print()
    
    if word_success:
        print("✓ Word document: RESEARCH_PAPER_SKILLFORGE.docx")
    else:
        print("✗ Word document: Failed")
    
    if pdf_success:
        print("✓ PDF document: RESEARCH_PAPER_SKILLFORGE.pdf")
    else:
        print("✗ PDF document: Failed")
    
    print()
    
    if word_success or pdf_success:
        print("✓ Conversion completed successfully!")
    else:
        print("✗ Conversion failed. Try using pandoc instead:")
        print("  python convert_paper_to_formats.py")
    
    print()

if __name__ == "__main__":
    main()

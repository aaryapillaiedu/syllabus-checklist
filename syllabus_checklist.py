import argparse
from pathlib import Path
from pypdf import PdfReader

def parse_args():
	parser = argparse.ArgumentParser(description = "Extract assignment names and deadlines from a course syllabus PDF.")
	parser.add_argument("pdf_path", help = "Path to the course syllabus PDF file.")
	return parser.parse_args()

def extract_pdf_text(pdf_path):
	path = Path(pdf_path)
	if not path.exists() or not path.is_file():
		raise FileNotFoundError("File not found: " + str(path))
	if path.suffix.lower() != ".pdf":
		raise ValueError("Expected a PDF file, got: " + str(path.name))

	reader = PdfReader(str(path))
	pages_text = []
	for page in reader.pages:
		text = page.extract_text()
		if text is None:
			text = ""
		if text.strip():
			pages_text.append(text)

		combined_text = "\n".join(pages_text)
		combined_text = combined_text.strip()
		if not combined_text:
			raise ValueError("No text found in the PDF file")
		return combined_text

def main():
	args = parse_args()
	try:
		raw_text = extract_pdf_text(args.pdf_path)
	except Exception as e:
		print("Error reading syllabus: " + str(e))
		raise SystemExit(1)
	print(raw_text)

if __name__ == "__main__":
	main()		

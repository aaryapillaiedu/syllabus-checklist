import argparse
import re
from datetime import datetime
from pathlib import Path
from pypdf import PdfReader

def parse_args():
	parser = argparse.ArgumentParser(description = "Extract assignment names and deadlines from a course syllabus PDF.")
	parser.add_argument("pdf_path", help = "Path to the course syllabus PDF file.")
	return parser.parse_args()

def extract_pdf_text(pdf_path):
	path = Path(pdf_path)
	# Checks to see if the path exists and is actually a file (not folder or anything else), raises error with suitable messgae if not
	if not path.exists() or not path.is_file():
		raise FileNotFoundError("File not found: " + str(path))
	#Checks extension now so non PDFs fail with suitable message
	if path.suffix.lower() != ".pdf":
		raise ValueError("Expected a PDF file, got: " + str(path.name))

	reader = PdfReader(str(path))
	pages_text = []
	for page in reader.pages:
		text = page.extract_text()
		#Creates an empty string for blank pages
		if text is None:
			text = ""
		if text.strip():
			pages_text.append(text)
	#We wait to read all text and then combine before checking if PDF is empy do that it doesnt raise unnecessary error
	combined_text = "\n".join(pages_text)
	combined_text = combined_text.strip()
	if not combined_text:
		raise ValueError("No text found in the PDF file")
	return combined_text

def extract_assignment_strings(raw_text):
	# Character matching from left to right, use (.+?) so title stops before due date starts
	pattern = re.compile(r"^\d+\s+(.+?)\s+([A-Z][a-z]+\s+\d{1,2},\s+\d{4})\s*$")
	extracted = []
	
	for line in raw_text.splitlines():
		clean_line = line.strip()
		match = pattern.match(clean_line)
		if match is not None:
			title = match.group(1).strip()
			date_str = match.group(2).strip()
			extracted.append((title, date_str))
	return extracted

def parse_assignment_dates(extracted_items):
	parsed_items = []
	for title, date_str in extracted_items:
		try:
			due_date = datetime.strptime(date_str, "%B %d, %Y")
		#Skips fake calender dates
		except ValueError:
			continue
		#Store in a dictionary so we can acess the values in later functions using the keys
		parsed_items.append({"title": title, "due_date": due_date})
	return parsed_items

def extract_due_date(item):
	return item["due_date"]

def sort_chronologically(items):
	return sorted(items, key = extract_due_date)

def countdown(due_date):
        today = datetime.now().date()
        assignment_date = due_date.date()
        days_left = (assignment_date - today).days
        if days_left < 0:
                overdue_days = abs(days_left)
                return "[" + str(overdue_days) + " day(s) overdue]"
        elif days_left == 0:
                return "[Due today]"
        else:
                return "[" + str(days_left) + " day(s) left]"

def make_checklist(items):
	if not items:
		return "Syllabus Checklist\n\nNo assignments and due dates found"
	result = "Syllabus Checklist\n\n"
	for item in items:
		formatted_date = item["due_date"].strftime("%B %d, %Y")
		countdown_date = countdown(item["due_date"])
		result = result + "- [ ] " + item["title"] + " --- " + formatted_date + " " + countdown_date + "\n"
	return result

def main():
	args = parse_args()
	try:
		raw_text = extract_pdf_text(args.pdf_path)
	except Exception as e:
		print("Error reading syllabus: " + str(e))
		#Stops the program immediately due to an error by raising an exit code
		raise SystemExit(1)
	extracted_items = extract_assignment_strings(raw_text)
	parsed_items = parse_assignment_dates(extracted_items)
	chronological_items = sort_chronologically(parsed_items)
	checklist = make_checklist(chronological_items)
	print(checklist)

if __name__ == "__main__":
	main()		

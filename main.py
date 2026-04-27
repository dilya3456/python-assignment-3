import os
import csv
import json


class FileManager:
    def __init__(self, filename):
        self.filename = filename

    def check_file(self):
        print("Checking file...")
        if os.path.exists(self.filename):
            print(f"File found: {self.filename}")
            return True
        else:
            print(f"Error: {self.filename} not found. Please download the file from LMS.")
            return False

    def create_output_folder(self, folder="output"):
        print("Checking output folder...")
        if not os.path.exists(folder):
            os.makedirs(folder)
            print(f"Output folder created: {folder}/")
        else:
            print(f"Output folder already exists: {folder}/")


class DataLoader:
    def __init__(self, filename):
        self.filename = filename
        self.students = []

    def load(self):
        print("Loading data...")
        try:
            with open(self.filename, "r", encoding="utf-8") as file:
                reader = csv.DictReader(file)
                self.students = list(reader)
            print(f"Data loaded successfully: {len(self.students)} students")
            return self.students
        except FileNotFoundError:
            print(f"Error: File '{self.filename}' not found. Please check the filename.")
            return []
        except Exception as e:
            print(f"Error while reading file: {e}")
            return []

    def preview(self, n=5):
        print(f"First {n} rows:")
        print("-" * 30)
        for student in self.students[:n]:
            print(
                f"{student['student_id']} | {student['age']} | {student['gender']} | "
                f"{student['country']} | GPA: {student['GPA']}"
            )
        print("-" * 30)


class DataAnalyser:
    def __init__(self, students):
        self.students = students
        self.result = {}
        self.top_scorers_count = 0
        self.gpa_values_first5 = []
        self.good_assignments_count = 0
        self.valid_students = []
        self.top10 = []
        self.top5 = []

    def get_top_students(self, students, n=10):
        return sorted(
            students,
            key=lambda x: float(x["final_exam_score"]),
            reverse=True
        )[:n]

    def format_top_students(self, students):
        formatted = []
        for i in range(len(students)):
            student = students[i]
            formatted.append({
                "rank": i + 1,
                "student_id": student["student_id"],
                "country": student["country"],
                "major": student["major"],
                "final_exam_score": float(student["final_exam_score"]),
                "GPA": float(student["GPA"])
            })
        return formatted

    def analyse(self):
        self.valid_students = []

        for student in self.students:
            try:
                float(student["final_exam_score"])
                float(student["GPA"])
                float(student["assignment_score"])
                self.valid_students.append(student)
            except ValueError:
                print(f"Warning: could not convert value for student {student['student_id']} — skipping row.")
                continue

        self.top10 = self.get_top_students(self.valid_students)
        self.top5 = self.get_top_students(self.valid_students, 5)

        top_scorers = list(filter(
            lambda s: float(s["final_exam_score"]) > 95,
            self.valid_students
        ))
        self.top_scorers_count = len(top_scorers)

        gpa_values = list(map(
            lambda s: float(s["GPA"]),
            self.valid_students
        ))
        self.gpa_values_first5 = gpa_values[:5]

        good_assignments = list(filter(
            lambda s: float(s["assignment_score"]) > 90,
            self.valid_students
        ))
        self.good_assignments_count = len(good_assignments)

        self.result = {
            "analysis": "Top 10 Students by Exam Score",
            "total_students": len(self.valid_students),
            "top_10": self.format_top_students(self.top10),
            "top_5": self.format_top_students(self.top5),
            "students_with_score_above_95": self.top_scorers_count,
            "gpa_values_first_5": self.gpa_values_first5,
            "students_with_assignment_above_90": self.good_assignments_count
        }

        return self.result

    def print_top_list(self, title, students):
        print("-" * 30)
        print(title)
        print("-" * 30)
        for i in range(len(students)):
            student = students[i]
            print(
                f"{i + 1}. {student['student_id']} | {student['country']} | "
                f"{student['major']} | Score: {student['final_exam_score']} | GPA: {student['GPA']}"
            )
        print("-" * 30)

    def print_results(self):
        self.print_top_list("Top 10 Students by Exam Score", self.top10)
        self.print_top_list("Top 5 Students by Exam Score", self.top5)

        print("-" * 30)
        print("Lambda / Map / Filter")
        print("-" * 30)
        print(f"final_exam_score > 95 : {self.top_scorers_count}")
        print(f"GPA values (first 5) : {self.gpa_values_first5}")
        print(f"assignment_score > 90 : {self.good_assignments_count}")
        print("-" * 30)

        print("=" * 30)
        print("ANALYSIS RESULT")
        print("=" * 30)
        print("Analysis :", self.result["analysis"])
        print("Total students :", self.result["total_students"])
        print("Top 10 saved to output/result.json")
        print("=" * 30)


class ResultSaver:
    def __init__(self, result, output_path):
        self.result = result
        self.output_path = output_path

    def save_json(self):
        try:
            with open(self.output_path, "w", encoding="utf-8") as file:
                json.dump(self.result, file, indent=4)
            print(f"Result saved to {self.output_path}")
        except Exception as e:
            print(f"Error while saving result: {e}")


if __name__ == "__main__":
    fm = FileManager("students.csv")

    if not fm.check_file():
        print("Stopping program.")
        exit()

    fm.create_output_folder()

    dl = DataLoader("students.csv")
    dl.load()
    dl.preview()

    analyser = DataAnalyser(dl.students)
    analyser.analyse()
    analyser.print_results()

    saver = ResultSaver(analyser.result, "output/result.json")
    saver.save_json()

    wrong_loader = DataLoader("wrong_file.csv")
    wrong_loader.load()
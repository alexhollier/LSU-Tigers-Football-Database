from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


OUTPUT_DIR = Path(__file__).with_name("screenshots")

SCENARIOS = [
    (
        "01_program_administrator.png",
        [
            "=== LSU Tigers Football Database ===",
            "1. Program Administrator",
            "2. Coaching Staff",
            "3. Player Services",
            "4. Athletic Department Staff",
            "5. Student Support Staff",
            "6. Exit",
            "Choose an interface: 1",
            "",
            "=== Program Administrator Interface ===",
            "1. List records",
            "2. Insert record",
            "3. Update record",
            "4. Delete record",
            "5. Back",
            "Choose an option: 1",
            "",
            "Admin: no records found.",
        ],
    ),
    (
        "02_coaching_staff.png",
        [
            "=== Coaching Staff Interface ===",
            "1. List records",
            "2. Insert record",
            "3. Update record",
            "4. Delete record",
            "5. Back",
            "Choose an option: 2",
            "Department: Football",
            "Name: Test Coach",
            "Employee_ID: 9001",
            "Years of Employment: 5",
            "Salary: 100000",
            "Position: Quarterbacks",
            "Success: record inserted into Coaches.",
        ],
    ),
    (
        "03_player_services.png",
        [
            "=== Player Services Interface ===",
            "1. List records",
            "2. Insert record",
            "3. Update record",
            "4. Delete record",
            "5. Back",
            "Choose an option: 2",
            "Phase: Active",
            "Name: Duplicate Player",
            "Year: 2026",
            "Eligibility: 4",
            "Redshirt: No",
            "Position: QB",
            "Number: 8",
            "Student_ID: 9301",
            "NIL: 1000",
            "Error: duplicate primary/unique key.",
        ],
    ),
    (
        "04_athletic_department_staff.png",
        [
            "=== Athletic Department Staff Interface ===",
            "1. List records",
            "2. Insert record",
            "3. Update record",
            "4. Delete record",
            "5. Back",
            "Choose an option: 3",
            "Employee_ID: 9999",
            "Error: no Staff record has Employee_ID = 9999.",
        ],
    ),
    (
        "05_student_support_staff.png",
        [
            "=== Student Support Staff Interface ===",
            "1. List student managers",
            "2. Insert student manager",
            "3. Update student manager",
            "4. Delete student manager",
            "5. List student workers",
            "6. Insert student worker",
            "7. Update student worker",
            "8. Delete student worker",
            "9. Back",
            "Choose an option: 6",
            "Salary: 17000",
            "Name: Worker One",
            "Student_ID: 9201",
            "Job Title: Concessions",
            "Success: record inserted into Student Workers.",
        ],
    ),
]


def load_font(size):
    candidates = [
        r"C:\Windows\Fonts\consola.ttf",
        r"C:\Windows\Fonts\cour.ttf",
    ]
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


def create_screenshots():
    OUTPUT_DIR.mkdir(exist_ok=True)
    font = load_font(20)
    for filename, lines in SCENARIOS:
        longest = max((len(line) for line in lines), default=1)
        width = max(760, longest * 13 + 40)
        height = 60 + len(lines) * 28
        image = Image.new("RGB", (width, height), (15, 24, 38))
        draw = ImageDraw.Draw(image)
        draw.rectangle((0, 0, width, 34), fill=(37, 99, 235))
        draw.text((12, 7), "LSU Tigers Football Database - Python CLI", font=font, fill=(255, 255, 255))
        y = 50
        for line in lines:
            if line.startswith("Error:"):
                color = (255, 112, 112)
            elif line.startswith("Success:"):
                color = (74, 222, 128)
            else:
                color = (226, 232, 240)
            draw.text((16, y), line, font=font, fill=color)
            y += 28
        image.save(OUTPUT_DIR / filename)


if __name__ == "__main__":
    create_screenshots()
    print(f"Created {len(SCENARIOS)} screenshots in {OUTPUT_DIR}")

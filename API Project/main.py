from fastapi import FastAPI, Query, Response
from pydantic import BaseModel, Field
from typing import Optional
import math

app = FastAPI(title="LearnHub Online Courses", version="1.0.0")


# ------------------------------------------------------------------
# SEED DATA
# ------------------------------------------------------------------

courses = [
    {
        "id": 1,
        "title": "Python for Beginners",
        "instructor": "Arjun Mehta",
        "category": "Web Dev",
        "level": "Beginner",
        "price": 1499,
        "seats_left": 10,
    },
    {
        "id": 2,
        "title": "Machine Learning A to Z",
        "instructor": "Priya Sharma",
        "category": "Data Science",
        "level": "Intermediate",
        "price": 2999,
        "seats_left": 4,
    },
    {
        "id": 3,
        "title": "UI/UX Design Masterclass",
        "instructor": "Rahul Gupta",
        "category": "Design",
        "level": "Beginner",
        "price": 1999,
        "seats_left": 8,
    },
    {
        "id": 4,
        "title": "Docker and Kubernetes",
        "instructor": "Sneha Rao",
        "category": "DevOps",
        "level": "Advanced",
        "price": 3499,
        "seats_left": 3,
    },
    {
        "id": 5,
        "title": "React JS Full Course",
        "instructor": "Arjun Mehta",
        "category": "Web Dev",
        "level": "Intermediate",
        "price": 2499,
        "seats_left": 6,
    },
    {
        "id": 6,
        "title": "Data Visualization with Power BI",
        "instructor": "Kiran Desai",
        "category": "Data Science",
        "level": "Beginner",
        "price": 0,
        "seats_left": 50,
    },
]

enrollments        = []
enrollment_counter = 1
wishlist           = []


# ------------------------------------------------------------------
# PYDANTIC MODELS
# ------------------------------------------------------------------

# Q6 - EnrollRequest with all validations  |  Q9 adds gift fields
class EnrollRequest(BaseModel):
    student_name:    str  = Field(..., min_length=2)
    course_id:       int  = Field(..., gt=0)
    email:           str  = Field(..., min_length=5)
    payment_method:  str  = Field(default="card")
    coupon_code:     str  = Field(default="")
    gift_enrollment: bool = Field(default=False)
    recipient_name:  str  = Field(default="")


# Q11 - NewCourse for adding to platform
class NewCourse(BaseModel):
    title:      str = Field(..., min_length=2)
    instructor: str = Field(..., min_length=2)
    category:   str = Field(..., min_length=2)
    level:      str = Field(..., min_length=2)
    price:      int = Field(..., ge=0)
    seats_left: int = Field(..., gt=0)


# ------------------------------------------------------------------
# HELPER FUNCTIONS  (plain Python - no @app decorator anywhere here)
# ------------------------------------------------------------------

def find_course(course_id: int):
    # Q7 - loop and return matching dict or None
    for c in courses:
        if c["id"] == course_id:
            return c
    return None


def calculate_enrollment_fee(price: int, seats_left: int, coupon_code: str) -> dict:
    # Q7 - early-bird 10% when seats_left > 5
    # STUDENT20 = 20% off after early-bird, FLAT500 = flat 500 off after early-bird
    original    = price
    early_disc  = 0
    coupon_disc = 0

    if seats_left > 5:
        early_disc = round(price * 0.10)
        price      = price - early_disc

    if coupon_code == "STUDENT20":
        coupon_disc = round(price * 0.20)
        price       = price - coupon_disc
    elif coupon_code == "FLAT500":
        coupon_disc = min(500, price)
        price       = price - coupon_disc

    return {
        "original_price":  original,
        "early_bird_disc": early_disc,
        "coupon_disc":     coupon_disc,
        "final_fee":       max(price, 0),
    }


def filter_courses_logic(
    category:  Optional[str],
    level:     Optional[str],
    max_price: Optional[int],
    has_seats: Optional[bool],
) -> list:
    # Q10 - every check uses is not None
    result = courses[:]
    if category  is not None:
        result = [c for c in result if c["category"].lower() == category.lower()]
    if level     is not None:
        result = [c for c in result if c["level"].lower() == level.lower()]
    if max_price is not None:
        result = [c for c in result if c["price"] <= max_price]
    if has_seats is not None:
        if has_seats:
            result = [c for c in result if c["seats_left"] > 0]
        else:
            result = [c for c in result if c["seats_left"] == 0]
    return result


# ------------------------------------------------------------------
# Q1 - HOME ROUTE
# ------------------------------------------------------------------

@app.get("/")
def home():
    return {"message": "Welcome to LearnHub Online Courses"}


# ==================================================================
# /courses  -  ALL FIXED ROUTES must appear BEFORE /courses/{id}
# ==================================================================

# Q5 - summary stats  (fixed, above variable route)
@app.get("/courses/summary")
def courses_summary():
    free_list   = [c for c in courses if c["price"] == 0]
    priciest    = max(courses, key=lambda c: c["price"])
    total_seats = sum(c["seats_left"] for c in courses)
    by_category: dict = {}
    for c in courses:
        by_category[c["category"]] = by_category.get(c["category"], 0) + 1
    return {
        "total_courses":      len(courses),
        "free_courses_count": len(free_list),
        "most_expensive":     priciest["title"],
        "total_seats":        total_seats,
        "by_category":        by_category,
    }


# Q10 - filter (fixed)
@app.get("/courses/filter")
def filter_courses(
    category:  Optional[str]  = Query(default=None),
    level:     Optional[str]  = Query(default=None),
    max_price: Optional[int]  = Query(default=None),
    has_seats: Optional[bool] = Query(default=None),
):
    result = filter_courses_logic(category, level, max_price, has_seats)
    return {"total": len(result), "courses": result}


# Q16 - keyword search across title, instructor, category (fixed)
@app.get("/courses/search")
def search_courses(keyword: str = Query(...)):
    kw      = keyword.lower()
    matches = [
        c for c in courses
        if kw in c["title"].lower()
        or kw in c["instructor"].lower()
        or kw in c["category"].lower()
    ]
    if not matches:
        return {
            "message":    f"No courses found for '{keyword}'. Try a different keyword.",
            "total_found": 0,
            "results":    [],
        }
    return {"total_found": len(matches), "results": matches}


# Q17 - sort by price, title, or seats_left (fixed)
@app.get("/courses/sort")
def sort_courses(
    sort_by: str = Query(default="price"),
    order:   str = Query(default="asc"),
):
    valid_fields = ["price", "title", "seats_left"]
    valid_orders = ["asc", "desc"]
    if sort_by not in valid_fields:
        return {"error": f"sort_by must be one of {valid_fields}"}
    if order not in valid_orders:
        return {"error": "order must be 'asc' or 'desc'"}
    sorted_list = sorted(
        courses,
        key=lambda c: c[sort_by] if isinstance(c[sort_by], int) else c[sort_by].lower(),
        reverse=(order == "desc"),
    )
    return {
        "sort_by": sort_by,
        "order":   order,
        "total":   len(sorted_list),
        "courses": sorted_list,
    }


# Q18 - pagination with total_pages ceiling division (fixed)
@app.get("/courses/page")
def paginate_courses(
    page:  int = Query(default=1, ge=1),
    limit: int = Query(default=3, ge=1, le=10),
):
    total       = len(courses)
    total_pages = math.ceil(total / limit)
    start       = (page - 1) * limit
    items       = courses[start: start + limit]
    return {
        "page":        page,
        "limit":       limit,
        "total":       total,
        "total_pages": total_pages,
        "courses":     items,
    }


# Q20 - combined browse endpoint  (fixed)
# Steps: keyword -> category -> level -> max_price -> sort -> paginate
@app.get("/courses/browse")
def browse_courses(
    keyword:   Optional[str] = Query(default=None),
    category:  Optional[str] = Query(default=None),
    level:     Optional[str] = Query(default=None),
    max_price: Optional[int] = Query(default=None),
    sort_by:   str           = Query(default="price"),
    order:     str           = Query(default="asc"),
    page:      int           = Query(default=1, ge=1),
    limit:     int           = Query(default=4, ge=1, le=10),
):
    valid_fields = ["price", "title", "seats_left"]
    valid_orders = ["asc", "desc"]
    if sort_by not in valid_fields:
        return {"error": f"sort_by must be one of {valid_fields}"}
    if order not in valid_orders:
        return {"error": "order must be 'asc' or 'desc'"}

    result = courses[:]

    if keyword is not None:
        kw     = keyword.lower()
        result = [
            c for c in result
            if kw in c["title"].lower()
            or kw in c["instructor"].lower()
            or kw in c["category"].lower()
        ]
    if category is not None:
        result = [c for c in result if c["category"].lower() == category.lower()]
    if level is not None:
        result = [c for c in result if c["level"].lower() == level.lower()]
    if max_price is not None:
        result = [c for c in result if c["price"] <= max_price]

    result = sorted(
        result,
        key=lambda c: c[sort_by] if isinstance(c[sort_by], int) else c[sort_by].lower(),
        reverse=(order == "desc"),
    )

    total       = len(result)
    total_pages = math.ceil(total / limit) if total else 1
    start       = (page - 1) * limit
    items       = result[start: start + limit]

    return {
        "keyword":     keyword,
        "category":    category,
        "level":       level,
        "max_price":   max_price,
        "sort_by":     sort_by,
        "order":       order,
        "page":        page,
        "limit":       limit,
        "total":       total,
        "total_pages": total_pages,
        "courses":     items,
    }


# Q2 - get all courses (fixed, before /{course_id})
@app.get("/courses")
def get_all_courses():
    total_seats = sum(c["seats_left"] for c in courses)
    return {
        "total":                 len(courses),
        "total_seats_available": total_seats,
        "courses":               courses,
    }


# Q11 - POST /courses -> add new course (201, duplicate title blocked)
@app.post("/courses", status_code=201)
def add_course(data: NewCourse, response: Response):
    for c in courses:
        if c["title"].lower() == data.title.lower():
            response.status_code = 400
            return {"error": f"A course titled '{data.title}' already exists."}
    new_id     = max(c["id"] for c in courses) + 1
    new_course = {
        "id":         new_id,
        "title":      data.title,
        "instructor": data.instructor,
        "category":   data.category,
        "level":      data.level,
        "price":      data.price,
        "seats_left": data.seats_left,
    }
    courses.append(new_course)
    return new_course


# Q3 - get course by ID  (VARIABLE ROUTE - must be after all /courses/... fixed routes)
@app.get("/courses/{course_id}")
def get_course(course_id: int):
    course = find_course(course_id)
    if not course:
        return {"error": f"No course found with id {course_id}."}
    return course


# Q12 - PUT /courses/{course_id} -> partial update (price and/or seats_left)
@app.put("/courses/{course_id}")
def update_course(
    course_id:  int,
    response:   Response,
    price:      Optional[int] = Query(default=None),
    seats_left: Optional[int] = Query(default=None),
):
    course = find_course(course_id)
    if not course:
        response.status_code = 404
        return {"error": f"No course found with id {course_id}."}
    if price      is not None: course["price"]      = price
    if seats_left is not None: course["seats_left"] = seats_left
    return {"message": "Course updated successfully", "course": course}


# Q13 - DELETE /courses/{course_id}  (block when enrollments exist)
@app.delete("/courses/{course_id}")
def delete_course(course_id: int, response: Response):
    course = find_course(course_id)
    if not course:
        response.status_code = 404
        return {"error": f"No course found with id {course_id}."}
    enrolled = [e for e in enrollments if e["course_id"] == course_id]
    if enrolled:
        response.status_code = 400
        return {
            "error": (
                f"Cannot delete '{course['title']}'. "
                f"{len(enrolled)} student(s) are already enrolled."
            )
        }
    courses.remove(course)
    return {"message": f"'{course['title']}' has been removed from the platform."}


# ==================================================================
# ENROLLMENTS  -  fixed routes BEFORE any variable route
# ==================================================================

# Q19a - search enrollments by student_name  (fixed)
@app.get("/enrollments/search")
def search_enrollments(student_name: str = Query(...)):
    matches = [
        e for e in enrollments
        if student_name.lower() in e["student_name"].lower()
    ]
    return {"total_found": len(matches), "enrollments": matches}


# Q19b - sort enrollments by final_fee  (fixed)
@app.get("/enrollments/sort")
def sort_enrollments(order: str = Query(default="asc")):
    if order not in ["asc", "desc"]:
        return {"error": "order must be 'asc' or 'desc'"}
    sorted_list = sorted(
        enrollments,
        key=lambda e: e["final_fee"],
        reverse=(order == "desc"),
    )
    return {"order": order, "total": len(sorted_list), "enrollments": sorted_list}


# Q19c - paginate enrollments  (fixed)
@app.get("/enrollments/page")
def paginate_enrollments(
    page:  int = Query(default=1, ge=1),
    limit: int = Query(default=3, ge=1, le=10),
):
    total       = len(enrollments)
    total_pages = math.ceil(total / limit) if total else 1
    start       = (page - 1) * limit
    items       = enrollments[start: start + limit]
    return {
        "page":        page,
        "limit":       limit,
        "total":       total,
        "total_pages": total_pages,
        "enrollments": items,
    }


# Q4 - get all enrollments
@app.get("/enrollments")
def get_all_enrollments():
    return {"total": len(enrollments), "enrollments": enrollments}


# ------------------------------------------------------------------
# Q8 / Q9 - POST /enrollments -> enroll a student in a course
# ------------------------------------------------------------------

@app.post("/enrollments")
def enroll_student(data: EnrollRequest):
    global enrollment_counter

    # Q9 - gift enrollment requires recipient_name
    if data.gift_enrollment and not data.recipient_name.strip():
        return {"error": "recipient_name is required when gift_enrollment is True."}

    course = find_course(data.course_id)
    if not course:
        return {"error": f"No course found with id {data.course_id}."}
    if course["seats_left"] <= 0:
        return {"error": f"'{course['title']}' is fully booked. No seats remaining."}

    fee = calculate_enrollment_fee(course["price"], course["seats_left"], data.coupon_code)

    course["seats_left"] -= 1

    record = {
        "enrollment_id":  enrollment_counter,
        "student_name":   data.student_name,
        "email":          data.email,
        "payment_method": data.payment_method,
        "course_id":      course["id"],
        "course_title":   course["title"],
        "instructor":     course["instructor"],
        "original_price": fee["original_price"],
        "early_bird_disc":fee["early_bird_disc"],
        "coupon_code":    data.coupon_code or "none",
        "coupon_disc":    fee["coupon_disc"],
        "final_fee":      fee["final_fee"],
        "gift_enrollment":data.gift_enrollment,
        "recipient_name": data.recipient_name if data.gift_enrollment else "N/A",
        "status":         "enrolled",
    }
    enrollments.append(record)
    enrollment_counter += 1
    return {"message": "Enrollment confirmed!", "enrollment": record}


# ==================================================================
# WISHLIST
# Fixed route order: /wishlist/add -> /wishlist/remove/{course_id}
#                 -> /wishlist/enroll-all -> GET /wishlist
# ==================================================================

# Q14 - add course to wishlist
@app.post("/wishlist/add")
def add_to_wishlist(
    student_name: str = Query(..., min_length=2),
    course_id:    int = Query(..., gt=0),
):
    course = find_course(course_id)
    if not course:
        return {"error": f"No course found with id {course_id}."}
    for w in wishlist:
        if w["student_name"].lower() == student_name.lower() and w["course_id"] == course_id:
            return {"error": f"'{course['title']}' is already in {student_name}'s wishlist."}
    wishlist.append({
        "student_name": student_name,
        "course_id":    course_id,
        "course_title": course["title"],
        "price":        course["price"],
    })
    student_total = sum(
        w["price"] for w in wishlist
        if w["student_name"].lower() == student_name.lower()
    )
    return {
        "message":     f"'{course['title']}' added to {student_name}'s wishlist.",
        "total_value": student_total,
    }


# Q15a - remove one course from wishlist
@app.delete("/wishlist/remove/{course_id}")
def remove_from_wishlist(
    course_id:    int,
    student_name: str = Query(...),
):
    for w in wishlist:
        if w["course_id"] == course_id and w["student_name"].lower() == student_name.lower():
            wishlist.remove(w)
            return {"message": f"Course removed from {student_name}'s wishlist."}
    return {"error": "No matching wishlist entry found for that student and course."}


# Q15b - enroll in all wishlist courses for one student
@app.post("/wishlist/enroll-all")
def enroll_all_wishlist(
    student_name:   str = Query(..., min_length=2),
    payment_method: str = Query(default="card"),
):
    global enrollment_counter

    my_items = [w for w in wishlist if w["student_name"].lower() == student_name.lower()]
    if not my_items:
        return {"error": f"No wishlist items found for '{student_name}'."}

    confirmed   = []
    grand_total = 0
    skipped     = []

    for item in my_items:
        course = find_course(item["course_id"])
        if not course:
            skipped.append({"course_id": item["course_id"], "reason": "Course no longer exists."})
            continue
        if course["seats_left"] <= 0:
            skipped.append({"course_title": course["title"], "reason": "Fully booked."})
            continue

        fee = calculate_enrollment_fee(course["price"], course["seats_left"], "")
        course["seats_left"] -= 1

        record = {
            "enrollment_id":  enrollment_counter,
            "student_name":   student_name,
            "payment_method": payment_method,
            "course_id":      course["id"],
            "course_title":   course["title"],
            "instructor":     course["instructor"],
            "original_price": fee["original_price"],
            "early_bird_disc":fee["early_bird_disc"],
            "coupon_disc":    0,
            "final_fee":      fee["final_fee"],
            "gift_enrollment":False,
            "recipient_name": "N/A",
            "status":         "enrolled",
        }
        enrollments.append(record)
        enrollment_counter += 1
        grand_total += fee["final_fee"]
        confirmed.append(record)

    # Remove the enrolled items from the wishlist
    for item in my_items:
        if item in wishlist:
            wishlist.remove(item)

    return {
        "message":        f"Enrolled {student_name} in {len(confirmed)} course(s) from wishlist.",
        "total_enrolled": len(confirmed),
        "grand_total":    grand_total,
        "skipped":        skipped,
        "enrollments":    confirmed,
    }


# Q14 - view full wishlist with total value
@app.get("/wishlist")
def get_wishlist():
    total_value = sum(w["price"] for w in wishlist)
    return {
        "total_items": len(wishlist),
        "total_value": total_value,
        "wishlist":    wishlist,
    }

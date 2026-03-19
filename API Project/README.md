### Online Course Platform
This is my final project for the FastAPI internship. I picked the Online Course Platform because it felt the most realistic to build — students, courses, enrollments, a wishlist, everything.
### What I Built
A backend API for an online learning platform called LearnHub. It lets you manage courses, enroll students, apply coupon discounts, and even bulk-enroll from a wishlist.

### Run the server
```
pip install -r requirements.txt
uvicorn main:app --reload
```
Open Swagger UI at: http://127.0.0.1:8000/docs

### What's Inside

GET /courses — lists all courses
POST /enrollments — enroll a student with coupon discount logic
GET /courses/filter — filter by category, level, price, seat availability
POST /courses — add a new course (blocks duplicates)
PUT /courses/{id} and DELETE /courses/{id} — update and remove
POST /wishlist/add + POST /wishlist/enroll-all — wishlist workflow
GET /courses/search — keyword search across title, instructor, category
GET /courses/sort — sort by price, title, or seats
GET /courses/page — pagination with total_pages
GET /courses/browse — all three combined in one endpoint




### Questions completed

|----|-----------|------------------------------|----------------------------------------|
| 1  | Beginner  | GET /                        | Home route                             |
| 2  | Beginner  | GET /courses                 | All courses + total_seats_available    |
| 3  | Beginner  | GET /courses/{course_id}     | Get by ID, error if not found          |
| 4  | Beginner  | GET /enrollments             | All enrollments + total                |
| 5  | Beginner  | GET /courses/summary         | Stats, free count, most expensive      |
| 6  | Easy      | POST /enrollments (model)    | EnrollRequest Pydantic validation      |
| 7  | Easy      | find_course(), calc fee()    | Helper functions, plain Python         |
| 8  | Easy      | POST /enrollments            | Use helpers, seats check, discount     |
| 9  | Easy      | gift_enrollment field        | Conditional validation logic           |
| 10 | Easy      | GET /courses/filter          | filter_courses_logic() + is not None   |
| 11 | Medium    | POST /courses                | Add course, 201, duplicate title check |
| 12 | Medium    | PUT /courses/{id}            | Partial update, 404 handling           |
| 13 | Medium    | DELETE /courses/{id}         | Block delete if enrollments exist      |
| 14 | Medium    | POST /wishlist/add           | Wishlist system, no duplicates         |
| 15 | Medium    | POST /wishlist/enroll-all    | Multi-step: wishlist → enroll → clear  |
| 16 | Hard      | GET /courses/search          | Keyword across title+instructor+cat    |
| 17 | Hard      | GET /courses/sort            | Validated sort_by + order              |
| 18 | Hard      | GET /courses/page            | Pagination with total_pages            |
| 19 | Hard      | GET /enrollments/search/sort/page | Secondary list search+sort+page   |
| 20 | Hard      | GET /courses/browse          | Combined: filter→sort→paginate         |


### Notes

All fixed routes (/summary, /search, /sort, etc.) are placed above /{course_id} in the file.
Helper functions are plain Python — no @app decorator on them.
Tested all 20 questions in Swagger UI with screenshots
from fastapi import FastAPI,HTTPException
import mysql.connector
from pydantic import BaseModel# it validates the data 





app=FastAPI()#it is object on class fastApi it is imp

class Students(BaseModel):
    
        name:str
        email:str
        course:str
    

@app.get("/")# it is the default route 
def home():
    return {"message":"welcome to FastAPI"}

@app.get("/health") 
def health():
#checks the databse conectivity working or not
    try:
        connection=get_db_connection()
        if connection.is_connected():
            connection.close()

            return {
                "status":"sucess",
                "message":"MySql connected successfully"
            }
    except mysql.connector.Error as error:
        return{
            "status":"Error",
            "message":str(error)
        }

    


def get_db_connection():
    connection=mysql.connector.connect(
    host="localhost",
    user="root",
    password="@Root123",
    database="FastAPI"    
    )

    return connection


@app.post("/students",status_code=201)
def create_student(student:Students):
    connection=get_db_connection()
    cursor=connection.cursor()

    query = """
        INSERT INTO students (name, email, course)
        VALUES (%s, %s, %s)
    """

    values = (
        student.name,
        student.email,
        student.course
    )

    cursor.execute(query,values)

    connection.commit()

    student_id=cursor.lastrowid

    cursor.close()
    connection.close()

    return{
         "message":"Student created sucessfully ",
         "student_id":student_id
    }

@app.get("/students")
def get_students():
    connection=get_db_connection()
    cursor=connection.cursor(dictionary=True)

    query="select * from students"

    cursor.execute(query)

    students=cursor.fetchall()
    cursor.close()
    connection.close()

    return{
        "students":students
    }

@app.get("/students/{student_id}")
def get_students(student_id:int):
    connection=get_db_connection()
    cursor=connection.cursor(dictionary=True)

    query="select * from students where id=%s"

    cursor.execute(query,(student_id,))
    students=cursor.fetchone()

    cursor.close()
    connection.close()

    if students is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return students

@app.put("/students/{student_id}")
def update_students(student_id:int,student:Students):
    connection=get_db_connection()
    cursor=connection.cursor()


    query="""
        UPDATE students
        SET name = %s, email = %s, course = %s
        WHERE id = %s
        
        """
    values=(
        student.name,
        student.email,
        student.course,
        student_id

        )

    cursor.execute(query,values)
    connection.commit()

    updated_rows=cursor.rowcount

    cursor.close()
    connection.close()

    if updated_rows == 0:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return {
        "message": "Student updated successfully"
    }


     

# for deleting record
@app.delete("/students/{student_id}")
def delete_students(student_id:int):
    connection=get_db_connection()
    cursor=connection.cursor()

    query="delete from students where id= %s"

    cursor.execute(query,(student_id,))
    connection.commit()

    deleted_rows=cursor.rowcount

    cursor.close()
    connection.close()

    if deleted_rows==0:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return {
        "message":"student deleted successfully"
    }

# making this class so that we can update any field instead of all fields

class StudentUpdate(BaseModel):
    name: str | None = None
    email: str | None = None
    course: str | None = None


@app.patch("/students/{student_id}")
def patch_update(student_id:int,student:StudentUpdate):
    connection=get_db_connection()
    cursor=connection.cursor()

    cursor.execute("select * from students where id=%s",(student_id,))

    existing_student = cursor.fetchone()

    if existing_student is None:
        cursor.close()
        connection.close()

        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    # Update name if provided
    if student.name is not None:
        cursor.execute(
            "UPDATE students SET name = %s WHERE id = %s",
            (student.name, student_id)
        )

    # Update email if provided
    if student.email is not None:
        cursor.execute(
            "UPDATE students SET email = %s WHERE id = %s",
            (student.email, student_id)
        )

    # Update course if provided
    if student.course is not None:
        cursor.execute(
            "UPDATE students SET course = %s WHERE id = %s",
            (student.course, student_id)
        )

    connection.commit()

    cursor.close()
    connection.close()

    return {
        "message": "Student details updated successfully"
    }






     





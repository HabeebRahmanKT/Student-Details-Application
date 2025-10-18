import mysql.connector.errors as sql_error
import mysql.connector as database
from _datetime import datetime
import PySimpleGUI as Sg
import sys
import os

BUNDLE_DIRECTORY = getattr(sys, '_MEIPASS', os.path.abspath(os.path.dirname(__file__)))

WINDOW_CLOSED = 'Window is closed'
PASSWORD_IS_CORRECT = 'password is correct'
NOT_FOUND = 'NO_DATA_FOUND'


def extract_roll_number_from_data(data):
    roll_number = NOT_FOUND
    try:
        roll_number = int(data[0][0:5])
    except ValueError:
        print('Value Error!')
    return roll_number


# This function gets all the details of a student from database
# by taking student roll number as argument
# and returns a tuple of details ONLY if the roll number is present in the table
def get_details_with_roll_no(_roll_number):
    cursor.execute(f"SELECT * FROM students_details WHERE School_On_Roll = {_roll_number}")
    details = cursor.fetchone()
    return details


# Beautifying data for the user
def justify_details(details):
    longest_student_name_length = 0
    longest_father_name_length = 0
    longest_mother_name_length = 0
    longest_address_length = 0
    for student_details in details:
        if longest_student_name_length < len(student_details[1]):
            longest_student_name_length = len(student_details[1])
        if longest_father_name_length < len(student_details[3]):
            longest_father_name_length = len(student_details[3])
        if longest_mother_name_length < len(student_details[4]):
            longest_mother_name_length = len(student_details[4])
        if longest_address_length < len(student_details[5]):
            longest_address_length = len(student_details[5])

    # Making the details of the student cleaner to view
    students_details_to_view = []
    for student_details in details:
        blank_space_after_student_name = longest_student_name_length - len(student_details[1]) + 5
        blank_space_after_father_name = longest_father_name_length - len(student_details[3]) + 5
        blank_space_after_mother_name = longest_mother_name_length - len(student_details[4]) + 5
        blank_space_after_address = longest_address_length - len(student_details[5]) + 5

        edited_data = f'{student_details[0]} :     ' \
                      f'{student_details[1]},{blank_space_after_student_name * " "}' \
                      f'{student_details[2]}    ' \
                      f'{student_details[3]},{blank_space_after_father_name * " "}' \
                      f'{student_details[4]},{blank_space_after_mother_name * " "}' \
                      f'{student_details[5]},{blank_space_after_address * " "}' \
                      f'{student_details[6]},     ' \
                      f'{student_details[7]}'

        students_details_to_view.append(edited_data)

    students_details_to_view.insert(0, f'ROLL NO     '
                                       f'NAME{(longest_student_name_length + 2) * " "}'
                                       f'DOB'
                                       f'           FATHER\'S NAME{(longest_father_name_length - 7) * " "}'
                                       f'MOTHER\'S NAME{(longest_mother_name_length - 7) * " "}'
                                       f'ADDRESS{(longest_address_length - 1) * " "}'
                                       f'AADHAAR NO.'
                                       f'       BANK ACCOUNT NO.')
    return students_details_to_view


def get_all_students():
    cursor.execute('SELECT * FROM students_details')
    students = cursor.fetchall()

    if students == []:
        return NOT_FOUND

    justified_students_details = justify_details(students)
    return justified_students_details


def delete_student(roll_no):
    cursor.execute(f'DELETE FROM students_details WHERE School_On_Roll = {roll_no}')
    connection.commit()


# Window for viewing the list of all students
def show_all_students():
    students = get_all_students()
    if students == NOT_FOUND:
        students = ['No student added...']

    window_layout = [
        [
            Sg.Text("Enter Student's School Roll No. : "),
            Sg.Input(key='STUDENT_ON_ROLL'),
            Sg.Button(key='SEARCH', button_text='Search'),
            Sg.Button(key='CLEAR', button_text='Clear filter', visible=False)
        ],
        [Sg.Listbox(key='STUDENTS_LIST', values=students, expand_x=True, pad=(0, (20, 0)),
                    expand_y=True, font=('Courier', 12), enable_events=True,
                    right_click_menu=['', ['View Details', 'Edit', 'Delete']])]
    ]

    window = Sg.Window('List of students', layout=window_layout, font=("Gill Sans MT", 11),
                       finalize=True, resizable=True)
    window.maximize()

    while True:
        event, values = window.read()

        if event == 'Exit' or event == Sg.WIN_CLOSED:
            window.close()
            break

        elif event == 'View Details':
            roll_number = extract_roll_number_from_data(values['STUDENTS_LIST'])

            if roll_number != NOT_FOUND:
                student_details = get_details_with_roll_no(roll_number)
                edited_details = f"Name            :   {student_details[1]}\n\n" \
                                 f"Date Of Birth   :   {student_details[2]}\n\n" \
                                 f"Fathers Name    :   {student_details[3]}\n\n" \
                                 f"Mothers Name    :   {student_details[4]}\n\n" \
                                 f"Address         :   {student_details[5]}\n\n" \
                                 f"Aadhaar Number  :   {student_details[6]}\n\n" \
                                 f"Account Number  :   {student_details[7]}"

                Sg.popup(edited_details, custom_text='Cancel', no_titlebar=True,
                         font=('Courier', 14), grab_anywhere=False)

        elif event == 'Edit':
            roll_number = extract_roll_number_from_data(values['STUDENTS_LIST'])

            if roll_number != NOT_FOUND:
                window.close()
                edit_student_window(roll_number)
                show_all_students()

        elif event == 'Delete':
            roll_number = extract_roll_number_from_data(values['STUDENTS_LIST'])

            if roll_number != NOT_FOUND:
                deletion_details = get_details_with_roll_no(roll_number)
                text_to_show = f'Confirm to delete student with\n' \
                               f'Roll number : {roll_number}\n' \
                               f'Name        : {deletion_details[1]}'
                user_conformation = Sg.popup_ok_cancel(text_to_show)

                if user_conformation == 'OK':
                    delete_student(roll_number)
                    students = get_all_students()
                    window['STUDENTS_LIST'].update(values=students)

        elif event == 'SEARCH':
            _roll_number = values['STUDENT_ON_ROLL']

            if _roll_number == '':
                window['STUDENTS_LIST'].update(values=students)
                continue
            try:
                details = get_details_with_roll_no(_roll_number)
            except sql_error.ProgrammingError:
                Sg.popup_ok("Enter a valid roll number to continue")

            else:
                if details is None:
                    Sg.popup_ok("No student is registered under this roll number")

                else:
                    details = [tuple(details)]
                    justified_student_details = justify_details(details)
                    window['STUDENTS_LIST'].update(values=justified_student_details)
                    window['SEARCH'].update(visible=False)
                    window['CLEAR'].update(visible=True)

        elif event == 'CLEAR':
            window['STUDENTS_LIST'].update(values=students)
            window['CLEAR'].update(visible=False)
            window['SEARCH'].update(visible=True)


# Window for editing details of an existing student
def edit_student_window(roll_number=NOT_FOUND):
    edit_window_layout = [
        [
            Sg.Text("Enter Student's School Roll No. : ", key='ON_ROLL_MESSAGE', pad=(5, 20)),
            Sg.Input(key='STUDENT_ON_ROLL'),
            Sg.Submit(key='ON_ROLL_SUBMIT')
        ],
        [
            Sg.Text("Full Name : ", expand_x=True),
            Sg.InputText(key="NAME", default_text="")
        ],
        [
            Sg.Text("Date Of Birth (YYYY-MM-DD) : ", expand_x=True),
            Sg.InputText(key="DOB")
        ],
        [
            Sg.Text("Father's Name : ", expand_x=True),
            Sg.InputText(key="FATHER_NAME")
        ],
        [
            Sg.Text("Mother's Name : ", expand_x=True),
            Sg.InputText(key="MOTHER_NAME")
        ],
        [
            Sg.Text("Address : ", expand_x=True),
            Sg.InputText(key="ADDRESS")
        ],
        [
            Sg.Text("Aadhaar Number : ", expand_x=True),
            Sg.InputText(key="AADHAAR_NO")
        ],
        [
            Sg.Text("Bank Account Number : ", expand_x=True),
            Sg.InputText(key="BANK_ACCOUNT_NO")
        ],
        [
            Sg.Submit(key="EDIT_SUBMIT", pad=(5, 50))
        ]

    ]
    edit_window = Sg.Window(title="View Student Detail", layout=edit_window_layout, font=("Gill Sans MT", 11),
                            resizable=True, finalize=True)
    edit_window.maximize()

    if roll_number != NOT_FOUND:
        edit_window['ON_ROLL_MESSAGE'].update(visible=False)
        edit_window['ON_ROLL_SUBMIT'].update(visible=False)

        try:
            details = get_details_with_roll_no(roll_number)
        except sql_error.ProgrammingError:
            Sg.popup_ok("Enter A Valid Roll Number To Continue")

        else:
            if details is None:
                Sg.popup_ok("No Student Is Registered Under This Roll Number")

            else:
                edit_window['STUDENT_ON_ROLL'].update(roll_number)
                edit_window['NAME'].update(details[1])
                edit_window['DOB'].update(details[2])
                edit_window['FATHER_NAME'].update(details[3])
                edit_window['MOTHER_NAME'].update(details[4])
                edit_window['ADDRESS'].update(details[5])
                edit_window['AADHAAR_NO'].update(details[6])
                edit_window['BANK_ACCOUNT_NO'].update(details[7])

    while True:
        event, values = edit_window.read()

        if event == 'Exit' or event == Sg.WIN_CLOSED:
            edit_window.close()
            break

        elif event == 'ON_ROLL_SUBMIT':
            if roll_number == NOT_FOUND:
                roll_number = values['STUDENT_ON_ROLL']

            try:
                details = get_details_with_roll_no(roll_number)

            except sql_error.ProgrammingError:
                Sg.popup_ok("Entered roll number is invalid")
                continue

            if details is None:
                Sg.popup_ok("No student is registered under this roll number")
                continue

            edit_window['NAME'].update(details[1])
            edit_window['DOB'].update(details[2])
            edit_window['FATHER_NAME'].update(details[3])
            edit_window['MOTHER_NAME'].update(details[4])
            edit_window['ADDRESS'].update(details[5])
            edit_window['AADHAAR_NO'].update(details[6])
            edit_window['BANK_ACCOUNT_NO'].update(details[7])

            roll_number = NOT_FOUND

        elif event == 'EDIT_SUBMIT':
            _roll_number = values['STUDENT_ON_ROLL']

            try:
                details = get_details_with_roll_no(_roll_number)
                date_of_birth = datetime.strptime(values["DOB"], "%Y-%m-%d").date()

            except sql_error.ProgrammingError:
                Sg.popup_ok("Enter A Valid Roll Number To Continue")
                continue

            except ValueError:
                Sg.popup_ok("Check The Format Of Date Of Birth")
                continue

            try:
                new_details = (int(values['STUDENT_ON_ROLL']),
                               values['NAME'],
                               date_of_birth,
                               values['FATHER_NAME'],
                               values['MOTHER_NAME'],
                               values['ADDRESS'], values['AADHAAR_NO'],
                               values['BANK_ACCOUNT_NO'])

                if new_details == details:
                    Sg.popup_ok("No data changed")
                    continue

                Sg.popup_ok("Confirm to change data")
                cursor.execute(f"DELETE FROM students_details WHERE School_On_Roll = {_roll_number}")

                add_student_query = "INSERT INTO students_details (School_On_Roll, Name, " \
                                    "Date_Of_Birth, Fathers_Name, Mothers_Name, Address, Aadhaar_No, " \
                                    "Bank_Account_Number)" \
                                    " VALUES (%s, %s, %s, %s, %s, %s, %s, %s) "

                # Execute the query
                cursor.execute(add_student_query, (_roll_number,  # Roll Number
                                                   new_details[1],  # Name
                                                   new_details[2],  # Date Of Birth
                                                   new_details[3],  # Father's Name
                                                   new_details[4],  # Mother's Name
                                                   new_details[5],  # Address
                                                   new_details[6],  # Aadhaar Number
                                                   new_details[7]))  # Bank Account Number
                # Saving the changes.
                connection.commit()

                Sg.popup_ok("Data Changed!")

            except ValueError:
                Sg.popup_ok("Enter a valid roll number to continue")


# Window for Viewing Details Of A Registered Student
# def view_student_window():
#     student_details_layout = [
#         [
#             Sg.Text("Enter Student's School Roll No. : "),
#             Sg.Input(key='STUDENT_ON_ROLL'),
#             Sg.Submit(key='SUBMIT', button_text='Search')
#         ],
#         [
#             Sg.Text(key='DETAILS_TEXT', visible=False, pad=(5, 50))
#         ]
#     ]
#
#     student_details_window = Sg.Window(title="View Student Detail", layout=student_details_layout,
#                                        resizable=True, finalize=True)
#     student_details_window.maximize()
#
#     while True:
#         event, values = student_details_window.read()
#
#         if event == 'Exit' or event == Sg.WIN_CLOSED:
#             student_details_window.close()
#             break
#
#         elif event == 'SUBMIT':
#             _roll_number = values['STUDENT_ON_ROLL']
#
#             try:
#                 details = get_details_with_roll_no(_roll_number)
#             except sql_error.ProgrammingError:
#                 Sg.popup_ok("Enter a valid roll number to continue")
#
#             else:
#                 if details is None:
#                     Sg.popup_ok("No student is registered under this roll number")
#
#                 else:
#                     details_text = f"Name            :   {details[1]}\n\n" \
#                                    f"Date Of Birth   :   {details[2]}\n\n" \
#                                    f"Fathers Name    :   {details[3]}\n\n" \
#                                    f"Mothers Name    :   {details[4]}\n\n" \
#                                    f"Address         :   {details[5]}\n\n" \
#                                    f"Aadhaar Number  :   {details[6]}\n\n" \
#                                    f"Account Number  :   {details[7]}"
#                     student_details_window['DETAILS_TEXT'].update(details_text, visible=True)


# Window for Adding A Student
def add_student_window():
    add_student_layout = [
        [
            Sg.Text("Enter Following Details", justification="center/top",
                    font=("Gill Sans MT", 13), expand_x=True, pad=(0, 16))
        ],
        [
            Sg.Text("School Roll Number : ", expand_x=True),
            Sg.InputText(key="SCHOOL_ROLL_NO", pad=(40, 8))
        ],
        [
            Sg.Text("Full Name : ", expand_x=True),
            Sg.InputText(key="NAME", pad=(40, 8))
        ],
        [
            Sg.Text("Date Of Birth (YYYY-MM-DD) : ", expand_x=True),
            Sg.InputText(key="DOB", pad=(40, 8))
        ],
        [
            Sg.Text("Father's Name : ", expand_x=True),
            Sg.InputText(key="FATHER_NAME", pad=(40, 8))
        ],
        [
            Sg.Text("Mother's Name : ", expand_x=True),
            Sg.InputText(key="MOTHER_NAME", pad=(40, 8))
        ],
        [
            Sg.Text("Address : ", expand_x=True),
            Sg.InputText(key="ADDRESS", pad=(40, 8))
        ],
        [
            Sg.Text("Aadhaar Number : ", expand_x=True),
            Sg.InputText(key="AADHAAR_NO", pad=(40, 8))
        ],
        [
            Sg.Text("Bank Account Number : ", expand_x=True),
            Sg.InputText(key="BANK_ACCOUNT_NO", pad=(40, 8))
        ],
        [
            Sg.Submit(key="SUBMIT", pad=(5, 50))
        ]
    ]

    add_window = Sg.Window(title="Add Student", layout=add_student_layout, element_padding=(5, 5), resizable=True,
                           font=("Gill Sans MT", 11)) \
        .finalize()
    add_window.maximize()

    while True:
        event, values = add_window.read()

        if event == 'Exit' or event == Sg.WIN_CLOSED:
            add_window.close()
            break

        elif event == "SUBMIT":
            try:
                roll_no = int(values["SCHOOL_ROLL_NO"])
            except ValueError:
                Sg.popup_ok('Enter a valid school roll number')
                continue

            name = values["NAME"].lstrip(' ')
            fathers_name = values["FATHER_NAME"].lstrip(' ')
            mothers_name = values["MOTHER_NAME"].lstrip(' ')
            address = values["ADDRESS"].lstrip(' ')
            aadhaar_no = values["AADHAAR_NO"].lstrip(' ')
            bank_account_no = values["BANK_ACCOUNT_NO"].lstrip(' ')

            if roll_no == 0:
                Sg.popup_ok('Zero cannot be assigned as a roll number')
                continue

            if (name, fathers_name, mothers_name, address) == ('', '', '', ''):
                Sg.popup_ok('Please fill the form completely')
                continue

            if len(aadhaar_no) != 12:
                Sg.popup_ok('Please check your Aadhaar number')
                continue

            try:
                date_of_birth = datetime.strptime(values["DOB"], "%Y-%m-%d").date()
            except ValueError:
                Sg.popup_ok("Check format of field Date Of Birth")

            else:
                add_student_query = "INSERT INTO students_details (School_On_Roll, Name, Date_Of_Birth, " \
                                    "Fathers_Name, Mothers_Name, Address, Aadhaar_No, Bank_Account_Number)" \
                                    " VALUES (%s, %s, %s, %s, %s, %s, %s, %s) "
                try:
                    # Execute the query
                    cursor.execute(add_student_query, (roll_no, name, date_of_birth, fathers_name,
                                                       mothers_name, address, aadhaar_no, bank_account_no))
                    # the connection is not autocommit by default. So we must commit to save our changes.
                    connection.commit()

                except sql_error.IntegrityError:
                    Sg.popup_ok("Another student is already registered under this school roll number!")

                except Exception as _e:
                    Sg.popup_ok("Error! ", _e)

                else:
                    add_window.close()
                    break


# Main window of the application
def home_window():
    gbsss_icon = os.path.abspath(os.path.join(BUNDLE_DIRECTORY, 'GBSSS.png'))

    layout = [
        [
            Sg.Text("Student Management System", font=('Gill Sans MT', 18), expand_x=True, justification="centre"),
        ],
        [Sg.Image(filename=gbsss_icon,
                  expand_x=True, expand_y=True)],
        [
            Sg.Button(key="ADD_BUTTON", button_text="Add a student", enable_events=True, expand_x=True),
            Sg.Button(key="EDIT_BUTTON", button_text="Edit a student", enable_events=True, expand_x=True),
            Sg.Button(key='STUDENTS_LIST', button_text='Show all students', enable_events=True, expand_x=True)
        ],
        [Sg.Text('This software is developed and managed by students of GBSSS (Computer Science)',
                 pad=(0, (8, 0)), font=('Gill Sans MT', 8))]
    ]

    window = Sg.Window(title="Students Management", layout=layout, size=(1000, 450), element_padding=(5, 10),
                       default_button_element_size=(10, 1), font=('Gill Sans MT', 12))

    while True:
        event, value = window.read()

        if event == 'Exit' or event == Sg.WIN_CLOSED:
            break

        elif event == "ADD_BUTTON":
            window.close()  # Main window is closed -> clicks 'Add Student' button for a new window
            add_student_window()  # Calling to show window to ADD A STUDENT
            home_window()  # Recalling the main window, to prevent whole software from closing

        elif event == "EDIT_BUTTON":
            window.close()  # Main window is closed -> clicks 'Add Student' button for a new window
            edit_student_window()  # Calling to show window to EDIT STUDENT DETAILS
            home_window()  # Recalling the main window, to prevent whole software from closing

        elif event == "STUDENTS_LIST":
            window.close()  # Main window is closed -> clicks 'Add Student' button for a new window
            show_all_students()  # Calling to show window to EDIT STUDENT DETAILS
            home_window()  # Recalling the main window, to prevent whole software from closing

        elif event == 'ABOUT':
            Sg.popup_ok('This software is developed and managed by students of GBSSS (Computer Science)')

    window.close()


# Password Window For Confirming The User
def get_authenticated():
    password_window_layout = [
        [
            Sg.Text('Username : ', pad=(5, (30, 5))),
            Sg.Input(key='USERNAME', pad=(5, (30, 5)))
        ],
        [
            Sg.Text("Password : "),
            Sg.Input(key="PASSWORD")
        ],
        [Sg.Submit(key='PASSWORD_SUBMIT', button_text='Login', pad=(5, (30, 10)))]
    ]

    password_window = Sg.Window(title="Login", layout=password_window_layout, font=('Gill Sans MT', 12),
                                element_justification='center')

    while True:
        event, values = password_window.read()

        if event == 'Exit' or event == Sg.WIN_CLOSED:
            password_window.close()
            return WINDOW_CLOSED

        elif event == 'PASSWORD_SUBMIT':
            username = values['USERNAME']
            password = values['PASSWORD']

            try:
                _connection = database.connect(
                    host="localhost",
                    user=username,
                    password=password
                )

            except sql_error.ProgrammingError:
                Sg.popup_ok('Incorrect username or password!')

            else:
                password_window.close()
                return _connection


Sg.theme("LightBlue3")
if __name__ == "__main__":
    connection = None

    while connection is None:
        connection = get_authenticated()

    if connection != WINDOW_CLOSED:
        try:
            cursor = connection.cursor()
        except Exception as e:
            Sg.popup_ok('Error! ' + str(e))

        else:
            try:
                cursor.execute("CREATE DATABASE students_data_base")
            except Exception as e:
                print(e)
            finally:
                try:
                    cursor.execute("USE students_data_base")
                    cursor.execute("CREATE TABLE students_details ( "
                                   "School_On_Roll INT PRIMARY KEY, "
                                   "Name VARCHAR(30), "
                                   "Date_Of_Birth DATE, "
                                   "Fathers_Name VARCHAR(30), "
                                   "Mothers_Name VARCHAR(30), "
                                   "Address VARCHAR(50), "
                                   "Aadhaar_No VARCHAR(12), "
                                   "Bank_Account_Number VARCHAR(18))")

                except Exception as e:
                    print(e)
                finally:
                    home_window()
                    connection.close()

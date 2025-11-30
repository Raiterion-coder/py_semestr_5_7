from flask import Flask, render_template, request, redirect
import json, os, smtplib
from email.message import EmailMessage
from flask_wtf import FlaskForm
from wtforms import StringField, EmailField, SelectField
from flask import send_from_directory
from wtforms.validators import DataRequired, Email

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret_key'


class AstronautForm(FlaskForm):
    surname = StringField('Фамилия', validators=[DataRequired()])
    name = StringField('Имя', validators=[DataRequired()])
    email = EmailField('Email', validators=[DataRequired(), Email()])
    education = StringField('Образование', validators=[DataRequired()])
    profession = SelectField(
        'Профессия',
        choices=[
            ('инженер-исследователь','инженер-исследователь'),
            ('пилот','пилот'),
            ('строитель','строитель'),
            ('экзобиолог','экзобиолог'),
            ('врач','врач'),
            ('инженер по терраформированию','инженер по терраформированию'),
            ('климатолог','климатолог'),
            ('специалист по радиационной защите','специалист по радиационной защите'),
            ('астрогеолог','астрогеолог'),
            ('гляциолог','гляциолог'),
            ('инженер жизнеобеспечения','инженер жизнеобеспечения'),
            ('метеоролог','метеоролог'),
            ('оператор марсохода','оператор марсохода'),
            ('киберинженер','киберинженер'),
            ('штурман','штурман'),
            ('пилот дронов','пилот дронов'),
        ],
        validators=[DataRequired()]
    )


@app.route('/')
@app.route('/index')
def index():
    return render_template('index.html', title='Добро пожаловать!')

@app.route('/list_prof/<list_type>')
def list_prof(list_type):
    professions = ['инженер','биолог','геолог','врач','пилот','физик','химик','механик','метеоролог','программист']
    if list_type not in ('ol','ul'):
        return render_template('error.html', title='Ошибка', message='Неверный тип списка')
    return render_template('list_prof.html', title='Список профессий', list_type=list_type, professions=professions)

@app.route('/distribution')
def distribution():
    with open('../PythonProject8/members/members.json','r',encoding='utf-8') as f:
        members = json.load(f)
    return render_template('distribution.html', title='Размещение', members=members)


@app.route('/member/<int:number>')
@app.route('/member/random')
def member(number=None):
    with open('../PythonProject8/members/members.json', 'r', encoding='utf-8') as f:
        members = json.load(f)

    if request.path == '/member/random':
        return render_template('member.html', title='Член экипажа', members=members, random_mode=True)

    if number:
        if 1 <= number <= len(members):
            return render_template('member.html', title='Член экипажа', member=members[number - 1])
        return render_template('error.html', title='Ошибка', message='Неверный номер')

    return render_template('error.html', title='Ошибка', message='Не указан номер')


@app.route('/room/<sex>/<int:age>')
def room(sex,age):
    return render_template('room.html', title='Оформление каюты', sex=sex, age=age)

@app.route('/astronaut_selection', methods=['GET', 'POST'])
def astronaut_selection():
    form = AstronautForm()
    if form.validate_on_submit():

        msg = EmailMessage()
        msg['Subject'] = 'Новая заявка добровольца'
        msg['From'] = 'your_email@example.com'
        msg['To'] = form.email.data

        text = (
            f"Фамилия: {form.surname.data}\n"
            f"Имя: {form.name.data}\n"
            f"Email: {form.email.data}\n"
            f"Образование: {form.education.data}\n"
            f"Профессия: {form.profession.data}\n"
            f"Пол: {form.sex.data}\n"
            f"Готовность остаться на Марсе: {'Да' if form.ready.data else 'Нет'}\n"
            f"Мотивация:\n{form.motivation.data}"
        )
        msg.set_content(text)

        photo = form.photo.data
        filename = photo.filename
        file_data = photo.read()

        msg.add_attachment(
            file_data,
            maintype='image',
            subtype=filename.split('.')[-1],
            filename=filename
        )

        # ---- Отправка через SMTP ----
        smtp_server = "smtp.gmail.com"
        smtp_port = 587
        smtp_login = "your_email@example.com"
        smtp_password = "your_password_or_app_password"

        with smtplib.SMTP(smtp_server, smtp_port) as smtp:
            smtp.starttls()
            smtp.login(smtp_login, smtp_password)
            smtp.send_message(msg)

        return redirect('/success')

    return render_template('astronaut_selection.html',
                           form=form,
                           title='Запись добровольцем')



@app.route('/members/photo/<filename>')
def serve_member_photo(filename):
    return send_from_directory('../../PycharmProjects/PythonProject7/members/photo', filename)

@app.route('/galery', methods=['GET', 'POST'])
def galery():
    upload_dir = '../PythonProject8/static/galery'
    os.makedirs(upload_dir, exist_ok=True)

    if request.method == 'POST':
        file = request.files.get('file')
        if file and file.filename:
            filename = file.filename
            file.save(os.path.join(upload_dir, filename))

    images = [img for img in os.listdir(upload_dir)
              if img.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.webp'))]

    return render_template('galery.html', title='Галерея', images=images)

@app.route('/success')
def success():
    return "Заявка успешно отправлена!"

if __name__=='__main__':
    app.run(port=8080, debug=True)

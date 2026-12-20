"""Fevronija$2b$12$lwVrIRESZQFNTEFO2Ad0ZenuGx.gbaDfAjYmNPuLCSW.g.KKJRO0W"""
"""Sekleteja$2b$12$AqukeKiOKxqwmuBc8vBTSuBbYzSSi4aa8EzwTeyGnHVpmjVLEOUM2"""
"""Epistima$2b$12$Ri9kVo0.XjfDU/PDWoucQunMZxHGDjNDW3JNyFOZXvoQcz3satQT2"""
autorize_page ="""
<!DOCTYPE html>
<html lang="cu">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Панель администратора</title>
    <link rel="stylesheet" href="https://slavonic.github.io/css/fonts.css" type="text/css">
</head>
<body>
    <div class="input_field">
        <header>
        <h3>Что надобно, мой Господин?</h3>
        </header>
        <img
    src="static/gamajun.jpg"
    alt="Гамаюн"
    width="300"
    height="450"
    loading="lazy"
    decoding="async">
        <br>
        <form action="/authorize" method="post">
            <div class="input_field">
                <span> Имя пользователя:</span>
                <input type="text" class="input_field" name="Username" placeholder="Имя пользователя" required="true">
            </div>
            <br>
            <div class="input_field">
                <span>Пароль:</span>
                <input type="password" size="100" maxlength="64" minlength="5" class="input_field" name="Password" placeholder="Пароль" required="true">
            </div>
            <br>
            <div class="btn-dviz">
                <input type="submit" class="btn" name="create" value="Войти">
            </div>
        </form>
    </div>
</body>
<style>
.input_field {
margin: 0 auto;
height: 35px;
width: 275px;
font-family: "Ponomar";
font-size: 20px;
border-radius: 10px;
margin-bottom: 15px;
}
.btn
{
height: 40px;
font-size: 20px;
width: 200px;
font-family: "Ponomar";
border-radius: 10px;
background-color: red;
color: black;
}
.btn-dviz
{
margin-left: 30px;
}
</style>
</html>"""
wrong_password="""
<!DOCTYPE html>
<html lang="cu">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Панель администратора</title>
    <link rel="stylesheet" href="https://slavonic.github.io/css/fonts.css" type="text/css">
</head>
<body>
    <div class="input_field">
        <header>
        <h3>Что надобно, мой Господин?</h3>
        </header>
        <img
    src="static/gamajun.JPG"
    alt="Гамаюн"
    width="300"
    height="450"
    loading="lazy"
    decoding="async">
        <br>
        <form action="/authorize" method="post">
            <div class="input_field">
                <span> Имя пользователя:</span>
                <input type="text" class="input_field" name="Username" placeholder="Имя пользователя" required="true">
            </div>
            <br>
            <div class="input_field">
                <span>Пароль:</span>
                <input type="password" size="100" maxlength="64" minlength="5" class="input_field" name="Password" placeholder="Пароль" required="true">
            </div>
            <br>
            <div class="btn-dviz">
                <input type="submit" class="btn" name="create" value="Войти">
            </div>
        </form>
    </div>
</body>
<style>
.input_field {
margin: 0 auto;
height: 35px;
width: 275px;
font-family: "Ponomar";
font-size: 20px;
border-radius: 10px;
margin-bottom: 15px;
}
.btn
{
height: 40px;
font-size: 20px;
width: 200px;
font-family: "Ponomar";
border-radius: 10px;
background-color: red;
color: black;
}
.btn-dviz
{
margin-left: 30px;
}
</style>
<script>
alert("Неправильное имя пользователя или пароль")
</script>
</html>"""
adminka_main="""
<!DOCTYPE html>
<html lang="cu">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Панель администратора</title>
    <link rel="stylesheet" href="https://slavonic.github.io/css/fonts.css" type="text/css">
</head>
<body>
<div class="input_field">
   <h1>БОЖИЕЙ ПОМОЩИ</h1>
</div>
</body>
<style>
.input_field {
margin: 0 auto;
height: 35px;
width: 275px;
font-family: "Ponomar";
font-size: 20px;
border-radius: 10px;
margin-bottom: 15px;
}   
</style>
<script>
alert("БОЖИЕЙ ПОМОЩИ НА ДЕНЬ!!!!")
</script>
</html>"""
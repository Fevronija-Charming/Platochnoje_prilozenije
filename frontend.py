from attr.validators import max_len
from datetime import datetime
from zoneinfo import ZoneInfo
import time
tallinn_tz = ZoneInfo("Europe/Tallinn")
from fastapi import FastAPI, HTTPException,Request
from fastapi import Form
from fastapi import BackgroundTasks
from starlette.background import BackgroundTask as backgroundtask
from fastapi.responses import RedirectResponse
from fastui.components import FireEvent
from fastui.forms import Textarea
from pydantic import BaseModel,Field
from fastapi.responses import HTMLResponse
from fastui import FastUI, AnyComponent, prebuilt_html, components as components
from fastui.components.display import DisplayMode,DisplayLookup
from fastui.events import GoToEvent, BackEvent, PageEvent
from fastapi.staticfiles import StaticFiles
gamajun=FastAPI()
gamajun.mount("/static",StaticFiles(directory="static"))
#Форма обратной связи
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
import os
from faststream.rabbit import RabbitBroker
broker=RabbitBroker(url=os.getenv("CLOUDAMQP_URL"))
engine = create_async_engine(os.getenv("DBURL"),echo=True,max_overflow=5,pool_size=5)
session_factory = async_sessionmaker(bind=engine,class_=AsyncSession,expire_on_commit=False,autoflush=True)
from datamodels import Platoky,Platok_Schema,Posechenije
from fastapi import status, Response
async def DB_registr_visit(message:str):
    message_replace=message.replace("->",";")
    message_split=message_replace.split(";")
    session = session_factory()
    async with session:
        posechenije_eks=Posechenije(Время_Посещения=message_split[1],IP_пользователя=message_split[3],
                                    Адрес_ресурса=message_split[5],Статус=int(message_split[7]),
    Время_Исполнения=message_split[9])
        session.add(posechenije_eks)
        await session.commit()
        await session.close()

async def registr_visit(message:str):
    async with broker:
        await broker.publish(message=f"{message}", queue="PLATOKY")
    return
@gamajun.post("/api/add",status_code=status.HTTP_201_CREATED)
async def insert_DB_platok_s_GrIntr(response:Response,background_task: BackgroundTasks,id: int = Form(),Название_Платка: str = Form(),
    Автор_Платка: str = Form(),Колорит_1: str = Form(), Колорит_2: str = Form(), Колорит_3: str= Form(),
    Колорит_4: str=Form(),Колорит_5: str=Form(),Узор_Темени: str=Form(),Узор_Сердцевины: str=Form(),
    Узор_Сторон: str=Form(),Узор_Углов:str=Form(),Узор_Края:str=Form(),Цветы_Орнамент:str=Form(),
    Изображённый_Цветок_1:str=Form(),Изображённый_Цветок_2:str=Form(),Изображённый_Цветок_3: str=Form(),
    Изображённый_Цветок_4: str=Form(),Изображённый_Цветок_5: str=Form(), Размер_Платка: str=Form(),
    Материал_Платка:str=Form(),Материал_Бахромы:str=Form()):
    platok_predstav = [str(id),Название_Платка,Автор_Платка,Колорит_1,Колорит_2, Колорит_3,Колорит_4,Колорит_5,Узор_Темени,
    Узор_Сердцевины,Узор_Сторон,Узор_Углов,Узор_Края, Цветы_Орнамент,Изображённый_Цветок_1,Изображённый_Цветок_2,
    Изображённый_Цветок_3, Изображённый_Цветок_4,Изображённый_Цветок_5,Размер_Платка,Материал_Платка,Материал_Бахромы]
    platok_label = ["id: ", "Название платка: ", "Автор платка: ", "Вариант окраски 1: ",
    "Вариант окраски 2: ", "Вариант окраски 3 ", "Вариант окраски 4: ", "Вариант окраски 5: ","Узор темени: ",
    "Узор сердцевины: ", "Узор сторон: ", "Узор углов: ", "Узор края: ","Соотношение цветов и узора: ",
    "Нарисованный цветок 1: ", "Нарисованный цветок 2: ","Нарисованный цветок 3: ", "Нарисованный цветок 4: ",
    "Нарисованный цветок 5: ","Размер платка: ", "Материал платка: ", "Материал бахромы: "]
    soobshenije = ""
    for i in range(len(platok_predstav)):
        soobshenije = soobshenije + platok_label[i] + " -> " + platok_predstav[i] + "; "
    #вывод тяжёлой задачи в фон
    #background_task.add_task(vstavka_platka,soobshenije,platok_predstav)
    try:
        session = session_factory()
        platoch_eksemp = Platoky(id=id,Название=Название_Платка,Автор=Автор_Платка, Колорит_1=Колорит_1,
        Колорит_2=Колорит_2, Колорит_3=Колорит_3,Колорит_4=Колорит_4, Колорит_5=Колорит_5,Узор_темени=Узор_Темени,
        Узор_сердцевины=Узор_Сердцевины,Узор_сторон=Узор_Сторон, Узор_углов=Узор_Углов,Узор_края=Узор_Края,
        Цветы_Орнамент=Цветы_Орнамент,Изображенный_Цветок_1=Изображённый_Цветок_1,
        Изображенный_Цветок_2=Изображённый_Цветок_2,Изображенный_Цветок_3=Изображённый_Цветок_3,
        Изображенный_Цветок_4=Изображённый_Цветок_4,Изображенный_Цветок_5=Изображённый_Цветок_5,
        Размер_Платка=Размер_Платка, Материал_Платка=Материал_Платка,
        Материал_Бахромы=Материал_Бахромы)
        session.add(platoch_eksemp)
        await session.commit()
        await session.close()
        try:
            async with broker:
                await broker.publish(message=f"{soobshenije}", queue="PLATOKY")
            try:
                response.status_code = status.HTTP_201_CREATED
                return RedirectResponse(url="https://feodosija-eb292e00e9e1.herokuapp.com/create.php",
                                                  status_code=301)
                # return components.FireEvent(event=GoToEvent(url="https://feodosija-eb292e00e9e1.herokuapp.com/zdarova.php"))
            except: HTTPException(status_code=500, detail="INTERNAL SERVER ERROR")
        except:
                raise HTTPException(status_code=500, detail="Проблема с брокером")
    except:
        raise HTTPException(status_code=500, detail="Проблема с БД при вставке данных")
class Otzyv(BaseModel):
    Ваше_имя: str =Field()
    Ваш_отзыв: str =Textarea(rows=5)
    Антибот_простое_число_от_1_до_100: int
#РЕГИСТРАЦИЯ ДАННЫХ
@gamajun.post("/api/otzyv_add", response_model=FastUI, response_model_exclude_none=True)
async def insert_DB_privycka_s_GrIntr(Ваше_имя: str = Form(), Ваш_отзыв: str= Form(), Антибот_простое_число_от_1_до_100:int= Form()):
    if Антибот_простое_число_от_1_до_100 not in [2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97]:
        return components.Page(components=[components.FireEvent(event=GoToEvent(url="/gamajun/403fail"))])
    if len(Ваш_отзыв)>2000 or len(Ваше_имя)>32:
        return components.Page(components=[components.FireEvent(event=GoToEvent(url="/gamajun/426fail"))])
    indefikator=0
    tochnoje_vremja = str(datetime.now())
    vremja_dizain = tochnoje_vremja[:-10]
    otnetka_vremeni = int(time.time())
    from prilozhenije import Otzyvy
    try:
        Otzyv_eksmpr=Otzyvy(Индефикатор_Автора=indefikator,Автор_Отзыва=Ваше_имя,Текст_Отзыва=Ваш_отзыв,
                            Время_Записи_Отзыва=vremja_dizain,Секунды_Записи_Отзыва=otnetka_vremeni)
        session=session_factory()
        session.add(Otzyv_eksmpr)
        await session.commit()
        await session.close()
        return components.Page(components=[components.FireEvent(event=GoToEvent(url="/gamajun/success"))])
    except:
        return components.Page(components=[components.FireEvent(event=GoToEvent(url="/gamajun/500fail"))])
@gamajun.get("/api/success", response_model=FastUI, response_model_exclude_none=True)
async def Success():
    return components.Page(components=[components.Heading(text="Спасибо за отзыв", level=1),
    components.Link(components=[components.Text(text="НА ГЛАВНУЮ СТРАНИЦУ")],on_click=GoToEvent(url="/gamajun/root")),],)
@gamajun.get("/api/500fail", response_model=FastUI, response_model_exclude_none=True)
async def Server_Erorr():
    return components.Page(components=[components.Heading(text="Status 500: internal error", level=1),
    components.Link(components=[components.Text(text="НА ГЛАВНУЮ СТРАНИЦУ")],on_click=GoToEvent(url="/gamajun/root")),],)
@gamajun.get("/api/403fail", response_model=FastUI, response_model_exclude_none=True)
async def Fordidden_Fail():
    return components.Page(components=[components.Heading(text="Status 403: forbidden", level=1),
    components.Link(components=[components.Text(text="НА ГЛАВНУЮ СТРАНИЦУ")],on_click=GoToEvent(url="/gamajun/root")),],)
@gamajun.get("/api/426fail", response_model=FastUI, response_model_exclude_none=True)
async def Unsproccessable_Fail():
    return components.Page(components=[components.Heading(text="Status 426: unprocessable entity", level=1),
    components.Link(components=[components.Text(text="НА ГЛАВНУЮ СТРАНИЦУ")],on_click=GoToEvent(url="/gamajun/root"))],)
@gamajun.get("/api/otzyv", response_model=FastUI,response_model_exclude_none=True)
async def create_otzyv():
    return components.Page(components=
                            [components.Heading(text="Здесь можно оставить отзыв о работе сайта",level=2),
                             components.ModelForm(model=Otzyv,submit_url="/gamajun/api/otzyv_add"),])

@gamajun.get("/api/root", response_model=FastUI, response_model_exclude_none=True)
async def show_urok():
        return components.Div(class_name="d-flex flex-column align-items-center",
                              components=
        [components.Heading(text="ЧТО НАДОБНО, МОЙ ГОСПОДИН ?", level=3),
        components.Image(src="static/charica1.jpg", width=340, height=520),
        components.Link(components=[components.Text(text="ПЛАТОЧНАЯ БАЗА ДАННЫХ")],on_click=GoToEvent(url="/gamajun/baza")),
        components.Link(components=[components.Text(text="СВЕДЕНИЯ О ХУДОЖНИКАХ ПАВЛОВОПОСАДСКОЙ МАНУФАКТУРЫ")],on_click=GoToEvent(url="/gamajun/hudozhniki")),
        components.Link(components=[components.Text(text="УРОК О КОЛОРИТАХ ПЛАТКОВ")],on_click=GoToEvent(url="/gamajun/koloriti")),
        components.Link(components=[components.Text(text="УРОК О СИМВОЛИКЕ ОРНАМЕНТА")],on_click=GoToEvent(url="/gamajun/symboli")),
        components.Link(components=[components.Text(text="ОСТАВИТЬ ОТЗЫВ О РАБОТЕ ПРИЛОЖЕНИЯ")],on_click=GoToEvent(url="/gamajun/otzyv")),
         components.Link(components=[components.Text(text="ЗАЙТИ В ПАНЕЛЬ РАЗРАБОТЧИКА")],on_click=GoToEvent(url="https://evfrosinija-b3f7142f3795.herokuapp.com"))],
                              )
#platoky Zlata Olshevskaja forma 3
class PlatochnaBaza(BaseModel):
    Название_Платка: str = Field(min_length=2, max_length=128)
    Фотография_1: str = Field(min_length=3, max_length=100)
class PlatochnaBazaNew(BaseModel):
    Автор: str = Field(min_length=2, max_length=32)
    Название: str = Field(min_length=2, max_length=128)
    Вид_Изделия: str = Field(min_length=3, max_length=100)
    Артикул: str = Field(min_length=3, max_length=100)
    Год_Создания: str = Field(min_length=3, max_length=100)
    Техника: str = Field(min_length=3, max_length=100)
    Материал: str = Field(min_length=3, max_length=100)
    Размер: str = Field(min_length=3, max_length=100)
    Примечание: str = Field(min_length=3, max_length=100)
    Фотография: str = Field(min_length=3, max_length=100)
class Merki(BaseModel):
    Название_Мерки: str = Field(min_length=2, max_length=512)
    Описание: str = Field(min_length=3, max_length=512)
    Фотография: str = Field(min_length=3, max_length=512)
data_merki=[Merki(Название_Мерки="Длина изделия по спинке",Описание="""В одиночку на самом себе замеряется от 7-го позвонка, 
опуская нить с тяжелым грузиком до звука падения этого грузика об пол; на другом человеке замеряется от ключной выемки до
пола. Следует учесть, что оптимальное расстояние от нижнего подола изделия до пола 3-5 см.""",Фотография="Семён Рыжов"),
Merki(Название_Мерки="Окружность груди", Описание="""Замеряется на глубоком вдохе, окружность ведётся по самой высокой точке груди""",
Фотография="ыыыы"),
Merki(Название_Мерки="Высота груди", Описание="""ыыыы""",
                  Фотография="ыыыы"),
Merki(Название_Мерки="Высота бедёр", Описание="""ыыыы""",
                  Фотография="ыыыы"),
Merki(Название_Мерки="Надгрудный объём", Описание="""ыыыы""",
                  Фотография="ыыыы"),
Merki(Название_Мерки="Подгрудный объём", Описание="""ыыыы""",
                  Фотография="ыыыы"),
Merki(Название_Мерки="Высота спинки до талии", Описание="""ыыыы""",
                  Фотография="ыыыы"),
Merki(Название_Мерки="Объём бёдер", Описание="""ыыыы""",
                  Фотография="ыыыы"),
Merki(Название_Мерки="Окружносьб шеи", Описание="""ыыыы""",
                  Фотография="ыыыы"),
Merki(Название_Мерки="Ширина плеча", Описание="""ыыыы""",
                  Фотография="ыыыы"),
Merki(Название_Мерки="Длина рукава", Описание="""ыыыы""",
                  Фотография="ыыыы"),
Merki(Название_Мерки="Высота бедра", Описание="""ыыыы""",
                  Фотография="ыыыы"),
            ]
@gamajun.get("/api/merki",response_model=FastUI,response_model_exclude_none=True)
async def otris_merki():
    return components.Page(components=
                            [components.Heading(text="Таблица данных по меркам",level=1),
                            components.Table(data=data_merki,columns=[DisplayLookup(field="Название_Мерки",title="Название_Мерки",mode=DisplayMode.markdown),
                                                                        DisplayLookup(field="Описание",title="Описание",mode=DisplayMode.markdown),
                                                                        DisplayLookup(field="Фотография",title="Фотография",
                                                                                      mode=DisplayMode.markdown)
                                                                         ],),], class_name=" align-items-center fs-1 text-center")
#platoky Semjon Ryzov forma 4
data_platoky_new=[
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Идеал", Вид_Изделия="Эскиз платка", Артикул="№ 986",Год_Создания="1965",
Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
Фотография="![esk-plat-zvezd-2032](static/esk-plat-ideal-986.jpg)", Размер="---"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Радуга", Вид_Изделия="Эскиз платка", Артикул="---",Год_Создания="1974",
Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
Фотография="![esk-plat-zvezd-2032](static/esk-plat-raduga.jpg)", Размер="---"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Солнышко", Вид_Изделия="Эскиз платка", Артикул="---",Год_Создания="1968",
Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
Фотография="![esk-plat-zvezd-2032](static/esk-plat-solnyshko.jpg)", Размер="---"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Снежинка", Вид_Изделия="Рисунок шали", Артикул="№ 1881",Год_Создания="1974",
Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
Фотография="![esk-plat-zvezd-2032](static/esk-plat-snezynka-1881.png)", Размер="86на87"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Звездочка", Вид_Изделия="Эскиз платка", Артикул="№ 2032",Год_Создания="1981",
Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
Фотография="![esk-plat-zvezd-2032](static/esk-plat-zvezd-2032.jpg)", Размер="60на59"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Розовая ветка", Вид_Изделия="Эскиз платка", Артикул="№ 1987",
                                   Год_Создания="1975",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-rozvetka-1987.jpg)", Размер="54на54"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Серебристый узор", Вид_Изделия="Эскиз платка", Артикул="№ 1988",
                                   Год_Создания="1975",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-serebuzor-1988.jpg)", Размер="60.5на58"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Вечер", Вид_Изделия="Эскиз платка", Артикул="№ 2074",
                                   Год_Создания="1975",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-vecher-2074.jpg)", Размер="57.5на57.5"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Голубка", Вид_Изделия="Эскиз платка", Артикул="№ 950",
                                   Год_Создания="1976",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-golubka-950.jpg)", Размер="54на54.8"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Огурцы", Вид_Изделия="Эскиз платка", Артикул="№ 2034",
                                   Год_Создания="1976",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ogurcy-2034.jpg)", Размер="59на60"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Зелёная кайма", Вид_Изделия="Эскиз платка", Артикул="№ 1985",
                                   Год_Создания="1976",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-zelkayma-1985.jpg)", Размер="56.5на56.5"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Зелёная кайма: вариант 1", Вид_Изделия="Платок", Артикул="ППУ-45",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="---",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-zelkayma-1.jpg)", Размер="95на95"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Зелёная кайма: вариант 2", Вид_Изделия="Платок", Артикул="ППУ-45",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="---",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-zelkayma-2.jpg)", Размер="95на95"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Зелёная кайма: вариант 3", Вид_Изделия="Платок", Артикул="ППУ-45",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="---",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppu-45-1.jpg)", Размер="95на95"),
#PlatochnaBazaNew(Название="Зелёная кайма: вариант 3", Вид_Изделия="Платок", Артикул="ППУ-45",
                                   #Год_Создания="---",
                                   #Материал="Шерсть", Техника="---", Примечание="---",
                                   #Фотография="![esk-plat-zvezd-2032](static/esk-plat-zelkayma-2.jpg)", Размер="95на95"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Зелёная кайма: вариант 1", Вид_Изделия="Платок", Артикул="ППД-96",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="Увеличенный узор",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-zelkayma-bol-1.jpg)", Размер="148на148"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Зелёная кайма: вариант 2", Вид_Изделия="Платок", Артикул="ППД-96",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="Увеличенный узор",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-zelkayma-bol-2.jpg)", Размер="148на148"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Зелёная кайма: вариант 3", Вид_Изделия="Платок", Артикул="ППД-96",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="Увеличенный узор",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-zelkayma-bol-3.jpg)", Размер="148на148"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Зелёная кайма: вариант 4", Вид_Изделия="Платок", Артикул="ППД-96",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="Увеличенный узор",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-zelkayma-bol-4.JPG)", Размер="148на148"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Зелёная кайма: вариант 5", Вид_Изделия="Платок", Артикул="ППД-96",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="Увеличенный узор",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-zelkayma-bol-5.jpg)", Размер="148на148"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Зелёная кайма: вариант 6", Вид_Изделия="Платок", Артикул="ППД-96",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="производства Баку с декоративной лентой",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppd-96-2.jpg)", Размер="140на140"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Узорчатый", Вид_Изделия="Эскиз платка", Артикул="№ 2033",
                                   Год_Создания="1975",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-uzor-2033.jpg)", Размер="68на68"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Идеал", Вид_Изделия="Эскиз платка", Артикул="№ 986",
                                   Год_Создания="1965",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ideal-986.png)", Размер="91на92"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Русский узор/Юбилейный", Вид_Изделия="Эскиз платка", Артикул="№ 1318",
                                   Год_Создания="1969",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-rusuzor-1318.png)", Размер="85на85"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Русский узор: вариант 1", Вид_Изделия="Платок", Артикул="ППК-33",
                                   Год_Создания="1974",
                                   Материал="Шерсть", Техника="Ручная набойка", Примечание="---",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppk-33-1.JPG)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Русский узор: вариант 2", Вид_Изделия="Платок", Артикул="ППК-33",
                                   Год_Создания="1974",
                                   Материал="Шерсть", Техника="Ручная набойка", Примечание="---",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppk-33-2.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Русский узор: вариант 3", Вид_Изделия="Платок", Артикул="ППК-33",
                                   Год_Создания="1974",
                                   Материал="Шерсть", Техника="Ручная набойка", Примечание="---",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppk-33-3.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Русский узор: вариант 1", Вид_Изделия="Платок", Артикул="---",
                                   Год_Создания="2011",
                                   Материал="Шерсть", Техника="Машинная печать", Примечание="Восстановлен Фаворитовой Еленой в 2010-ом году",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-rusuzor-new-1.jpg)", Размер="148на148"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Русский узор: вариант 2", Вид_Изделия="Платок", Артикул="---",
                                   Год_Создания="2011",
                                   Материал="Шерсть", Техника="Машинная печать", Примечание="Восстановлен Фаворитовой Еленой в 2010-ом году",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-rusuzor-new-2.jpg)", Размер="148на148"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Русский узор: вариант 3", Вид_Изделия="Платок", Артикул="---",
                                   Год_Создания="2011",
                                   Материал="Шерсть", Техника="Машинная печать", Примечание="Восстановлен Фаворитовой Еленой в 2010-ом году",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-rusuzor-new-3.jpg)", Размер="148на148"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Русский узор: вариант 4", Вид_Изделия="Платок", Артикул="---",
                                   Год_Создания="2011",
                                   Материал="Шерсть", Техника="Машинная печать", Примечание="Восстановлен Фаворитовой Еленой в 2010-ом году",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-rusuzor-new-4.jpg)", Размер="148на148"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Русский узор: вариант 5", Вид_Изделия="Платок", Артикул="---",
                                   Год_Создания="2011",
                                   Материал="Шерсть", Техника="Машинная печать", Примечание="Восстановлен Фаворитовой Еленой в 2010-ом году",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-rusuzor-new-5.jpg)", Размер="148на148"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Русский узор: вариант 6", Вид_Изделия="Платок", Артикул="---",
                                   Год_Создания="2011",
                                   Материал="Шерсть", Техника="Машинная печать", Примечание="Восстановлен Фаворитовой Еленой в 2010-ом году",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-rusuzor-new-6.jpg)", Размер="148на148"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Золотистый узор", Вид_Изделия="Эскиз платка", Артикул="№ 1767",
                                   Год_Создания="---",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-zolotuz-1767.jpg)", Размер="---"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Русский узор 2", Вид_Изделия="Платок", Артикул="---",
                                   Год_Создания="---",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Вариант с чеканкой",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-rusuzor-2.jpg)", Размер="95на95"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Астры", Вид_Изделия="Эскиз платка", Артикул="№ 1599",
                                   Год_Создания="---",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-astry-1599.jpg)", Размер="---"),
##PlatochnaBazaNew(Название="Русский узор 3", Вид_Изделия="Эскиз платка", Артикул="№ 1767",
                                   #Год_Создания="---",
                                   #Материал="Шерсть", Техника="---", Примечание="Вариант Русский узор с только цветочным орнаментом",
                                   #Фотография="![esk-plat-zvezd-2032](static/esk-plat-rusuzor-3.jpg)", Размер="95на95"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Русский узор 3: вариант 1", Вид_Изделия="Платок", Артикул="ППФ-43",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="Вариант Русский узор с только цветочным орнаментом",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppf-43-1.jpg)", Размер="95на95"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Русский узор 3: вариант 2", Вид_Изделия="Платок", Артикул="ППФ-43",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="Вариант Русский узор с только цветочным орнаментом",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppf-43-2.jpg)", Размер="95на95"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Кайма", Вид_Изделия="Рисунок шали", Артикул="№ 1741",
                                   Год_Создания="1972",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-kayma-1741.png)", Размер="88на88"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Хохлома", Вид_Изделия="Эскиз платка", Артикул="№ 2071",
                                   Год_Создания="1976",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-2071-hohloma.jpg)", Размер="56.5на56.5"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Россиянка", Вид_Изделия="Эскиз платка", Артикул="---",
                                   Год_Создания="1983",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-platka-rossijanka.png)", Размер="65на82"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Анджела", Вид_Изделия="Эскиз платка", Артикул="№ 1914",
                                   Год_Создания="---",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-anzel-1914.jpg)", Размер="---"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Без названия 1", Вид_Изделия="Эскиз платка", Артикул="№ 235",
                                   Год_Создания="1975",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-235-1.jpg)", Размер="61на61"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Тюльпан 3", Вид_Изделия="Эскиз платка", Артикул="№ 1985",
                                   Год_Создания="1975",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-tulpan-1985.jpg)", Размер="59,5на58,5"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Силуэт", Вид_Изделия="Эскиз платка", Артикул="№ 2072",
                                   Год_Создания="1974",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-siluet-2072.png)", Размер="90на90"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Без названия 2", Вид_Изделия="Эскиз платка", Артикул="№ 1004",
                                   Год_Создания="1966",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-platka-1004.png)", Размер="86.5на86.5"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Без названия 3", Вид_Изделия="Рисунок шали", Артикул="№ 135/89",
                                   Год_Создания="1965",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-135_89.png)", Размер="84на91"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Серые ромашки", Вид_Изделия="Платок", Артикул="ППК-7",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="Узор с концентрическими ромашковыми кругами с тюльпанами в букетах",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppk-7.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Концентрический Маки", Вид_Изделия="Эскиз платка", Артикул="---",
                                   Год_Создания="---",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-kontnentr-maki.jpg)", Размер="---"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Концентрический радужный", Вид_Изделия="Шаль", Артикул="ППК-37",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="радужный круговой мотив",
                                   Фотография="![esk-plat-rusuzor](static/esk-plat-ppk-37.jpg)", Размер="148на148"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Павловский узор", Вид_Изделия="Эскиз платка", Артикул="ППК-35",
                                   Год_Создания="1974",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-uzor.jpg)", Размер="---"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Концентрический", Вид_Изделия="Эскиз платка", Артикул="№ 211",
                                   Год_Создания="1959",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-kontsentrich-211.jpg)", Размер="78на84"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Концентрический мотив 1", Вид_Изделия="Шаль", Артикул="ППХ-126",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="с двумя концентрическими цветочными кругами в среднике и цветочным мотивом по кайме",
                                   Фотография="![esk-plat-rusuzor](static/esk-plat-krug-pph-126.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Концентрический мотив 2", Вид_Изделия="Шаль", Артикул="ППХ-127",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="с концентрическими кругами",
                                   Фотография="![esk-plat-rusuzor](static/esk-plat-krug-pph-127.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Концентрический мотив 3", Вид_Изделия="Шаль", Артикул="ППХ-128",
                                   Год_Создания="---",
                                   Материал="Хлопок", Техника="Ручная набойка", Примечание="с концентрическими кругами",
                                   Фотография="![esk-plat-rusuzor](static/esk-plat-krug-pph-128.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Концентрический мотив 4", Вид_Изделия="Шаль", Артикул="ППХ-130",
                                   Год_Создания="---",
                                   Материал="Хлопок", Техника="---", Примечание="концентрические круги с декором сердечки",
                                   Фотография="![esk-plat-rusuzor](static/esk-plat-krug-pph-130.JPG)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Концентрический мотив 5 вариант 1", Вид_Изделия="Шаль", Артикул="ППХ-131",
                                   Год_Создания="---",
                                   Материал="Хлопок", Техника="---", Примечание="вариации концентрических кругов",
                                   Фотография="![esk-plat-rusuzor](static/esk-plat-krug-pph-131-1.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Концентрический мотив 5 вариант 2", Вид_Изделия="Шаль", Артикул="ППХ-131",
                                   Год_Создания="---",
                                   Материал="Хлопок", Техника="---", Примечание="вариации концентрических кругов",
                                   Фотография="![esk-plat-rusuzor](static/esk-plat-krug-pph-131-2.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Концентрический мотив 5 вариант 3", Вид_Изделия="Шаль", Артикул="ППХ-131",
                                   Год_Создания="---",
                                   Материал="Хлопок", Техника="---", Примечание="вариации концентрических кругов",
                                   Фотография="![esk-plat-rusuzor](static/esk-plat-krug-pph-131-3.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Концентрический мотив 6 вариант 1", Вид_Изделия="Шаль", Артикул="ППХ-132",
                                   Год_Создания="---",
                                   Материал="Хлопок", Техника="---", Примечание="вариации концентрических кругов",
                                   Фотография="![esk-plat-rusuzor](static/esk-plat-krug-pph-132-1.JPG)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Концентрический мотив 6 вариант 2", Вид_Изделия="Шаль", Артикул="ППХ-132",
                                   Год_Создания="---",
                                   Материал="Хлопок", Техника="---", Примечание="вариации концентрических кругов",
                                   Фотография="![esk-plat-rusuzor](static/esk-plat-krug-pph-132-2.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Концентрический мотив 6 вариант 3", Вид_Изделия="Шаль", Артикул="ППХ-132",
                                   Год_Создания="---",
                                   Материал="Хлопок", Техника="---", Примечание="вариации концентрических кругов",
                                   Фотография="![esk-plat-rusuzor](static/esk-plat-krug-pph-132-3.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Концентрический мотив 7", Вид_Изделия="Шаль", Артикул="ППХ-133",
                                   Год_Создания="---",
                                   Материал="Хлопок", Техника="---", Примечание="цветочные концентрические круги",
                                   Фотография="![esk-plat-rusuzor](static/esk-plat-krug-pph-133.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППХ-103", Вид_Изделия="Шаль", Артикул="ППХ-103",
                                   Год_Создания="---",
                                   Материал="Хлопок", Техника="---", Примечание="с розами, хризантемами и гирляндами из ромашек",
                                   Фотография="![esk-plat-rusuzor](static/esk-plat-pph-103.JPG)", Размер="---"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППХ-118: вариант 1", Вид_Изделия="Шаль", Артикул="ППХ-118",
                                   Год_Создания="---",
                                   Материал="Хлопок", Техника="---", Примечание="с угловыми гирляндами, букетами и ситцевым средником",
                                   Фотография="![esk-plat-rusuzor](static/esk-plat-pph-118-1.jpg)", Размер="---"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППХ-118: вариант 2", Вид_Изделия="Шаль", Артикул="ППХ-118",
                                   Год_Создания="---",
                                   Материал="Хлопок", Техника="---", Примечание="с угловыми гирляндами, букетами и ситцевым средником",
                                   Фотография="![esk-plat-rusuzor](static/esk-plat-pph-118-2.jpg)", Размер="---"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Без названия 4", Вид_Изделия="Рисунок шали", Артикул="№ 132",
                                   Год_Создания="1958",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-shawl-132.png)", Размер="78.5на90.5"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППХ-16: вариант 1", Вид_Изделия="Шаль", Артикул="ППХ-16",
                                   Год_Создания="---",
                                   Материал="Хлопок", Техника="---", Примечание="на основе крока № 132",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-pph-16-1.JPG)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППХ-16: вариант 2", Вид_Изделия="Шаль", Артикул="ППХ-16",
                                   Год_Создания="---",
                                   Материал="Хлопок", Техника="---", Примечание="на основе крока № 132",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-pph-16-2.JPG)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Без названия 10", Вид_Изделия="Эскиз шали", Артикул="№ 209",
                                   Год_Создания="1959",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-shawl-209.png)", Размер="84.5на84.5"),
#PlatochnaBazaNew(Название="Четвёртый праздник: вариант 1", Вид_Изделия="Платок", Артикул="ППХ-3",
                                   #Год_Создания="---",
                            #Материал="Хлопок", Техника="---", Примечание="Серия Четыре праздника",
                                   #Фотография="![esk-plat-zvezd-2032](static/esk-plat-prazd-4.jpg)", Размер="150на150"),
#PlatochnaBazaNew(Название="Четвёртый праздник: вариант 2", Вид_Изделия="Платок", Артикул="ППХ-3",
                                   #Год_Создания="---",
                            #Материал="Хлопок", Техника="---", Примечание="Серия Четыре праздника",
                                   #Фотография="![esk-plat-zvezd-2032](static/esk-plat-prazd-4a.jpg)", Размер="150на150"),
#PlatochnaBazaNew(Название="Четвёртый праздник: вариант 3", Вид_Изделия="Платок", Артикул="ППХ-3",
                                   #Год_Создания="---",
                            #Материал="Хлопок", Техника="---", Примечание="Серия Четыре праздника",
                                   #Фотография="![esk-plat-zvezd-2032](static/esk-plat-prazd-4a.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Четвёртый праздник: вариант 1", Вид_Изделия="Шаль", Артикул="ППХ-3",
                                   Год_Создания="---",
                            Материал="Хлопок", Техника="---", Примечание="Серия Четыре праздника",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-pph-3-1.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Четвёртый праздник: вариант 2", Вид_Изделия="Шаль", Артикул="ППХ-3",
                                   Год_Создания="---",
                            Материал="Хлопок", Техника="---", Примечание="Серия Четыре праздника",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-pph-3-2.jpg)", Размер="150на150"),
#PlatochnaBazaNew(Название="Четвёртый праздник: вариант 6", Вид_Изделия="Платок", Артикул="ППХ-3",
                                   #Год_Создания="---",
                            #Материал="Хлопок", Техника="---", Примечание="Серия Четыре праздника",
                                   #Фотография="![esk-plat-zvezd-2032](static/esk-plat-pph-3-3.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Четвёртый праздник: вариант 3", Вид_Изделия="Шаль", Артикул="ППХ-3",
                                   Год_Создания="---",
                            Материал="Хлопок", Техника="---", Примечание="Серия Четыре праздника",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-pph-3-4.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Четвёртый праздник", Вид_Изделия="Шаль", Артикул="ППБ-24",
                                   Год_Создания="---",
                            Материал="Шерсть", Техника="---", Примечание="Серия Четыре праздника",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppb-24.jpg)", Размер="---"),
#PlatochnaBazaNew(Название="Разноугольный праздник: вариант 1", Вид_Изделия="Шаль", Артикул="---",
                                   #Год_Создания="1965",
                            #Материал="Шерсть", Техника="---", Примечание="Серия Четыре праздника",
                                   #Фотография="![esk-plat-zvezd-2032](static/esk-plat-chet-prazd-1.JPG)", Размер="---"),
##PlatochnaBazaNew(Название="Разноугольный праздник: вариант 2", Вид_Изделия="Шаль", Артикул="---",
                                   #Год_Создания="1965",
                            #Материал="Шерсть", Техника="---", Примечание="Серия Четыре праздника",
                                   #Фотография="![esk-plat-zvezd-2032](static/esk-plat-chet-prazd-2.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Разноугольный праздник: вариант 1", Вид_Изделия="Шаль", Артикул="ППБ-20",
                                   Год_Создания="1965",
                            Материал="Шерсть", Техника="---", Примечание="Серия Четыре праздника",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppb-20-33.JPG)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Разноугольный праздник: вариант 2", Вид_Изделия="Шаль", Артикул="ППБ-20",
                                   Год_Создания="1965",
                            Материал="Шерсть", Техника="---", Примечание="Серия Четыре праздника",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppb-20-22.JPG)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Разноугольный праздник: вариант 3", Вид_Изделия="Шаль", Артикул="ППБ-20",
                                   Год_Создания="1965",
                            Материал="Шерсть", Техника="---", Примечание="Серия Четыре праздника",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppb-20-11.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Первый праздник: вариант 1", Вид_Изделия="Шаль", Артикул="ППБ-21",
                                   Год_Создания="---",
                            Материал="Шерсть", Техника="---", Примечание="Серия Четыре праздника",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-prazd-1.jpg)", Размер="150на150"),
#PlatochnaBazaNew(Название="Первый праздник: вариант 2", Вид_Изделия="Шаль", Артикул="ППБ-21",
                                   #Год_Создания="---",
                            #Материал="Шерсть", Техника="---", Примечание="Серия Четыре праздника",
                                   ##Фотография="![esk-plat-zvezd-2032](static/esk-plat-prazd-1a.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Первый праздник: вариант 2", Вид_Изделия="Шаль", Артикул="ППБ-21",
                                   Год_Создания="---",
                            Материал="Шерсть", Техника="---", Примечание="Серия Четыре праздника",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppb-21-A.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Первый праздник: вариант 3", Вид_Изделия="Шаль", Артикул="ППБ-21",
                                   Год_Создания="---",
                            Материал="Шерсть", Техника="---", Примечание="Серия Четыре праздника",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppb-21-B.JPG)", Размер="150на150"),
#PlatochnaBazaNew(Название="Первый праздник: вариант 3", Вид_Изделия="Шаль", Артикул="ППБ-21",
                                   #Год_Создания="---",
                            ##Материал="Шерсть", Техника="---", Примечание="Серия Четыре праздника",
                                   #Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppb-21-C.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Первый праздник: вариант 4", Вид_Изделия="Шаль", Артикул="ППБ-21",
                                   Год_Создания="---",
                            Материал="Шерсть", Техника="---", Примечание="Серия Четыре праздника",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-prazd-2.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Второй праздник: вариант 1", Вид_Изделия="Шаль", Артикул="ППБ-22",
                                   Год_Создания="---",
                            Материал="Шерсть", Техника="---", Примечание="Серия Четыре праздника",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppb-22-2.JPG)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Второй праздник: Японский", Вид_Изделия="Шаль", Артикул="ППБ-22",
                                   Год_Создания="---",
                            Материал="Шерсть", Техника="---", Примечание="Серия Четыре праздника, производство Япония",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppb-22-j.jpg)", Размер="132на132"),
#PlatochnaBazaNew(Название="Третий праздник", Вид_Изделия="Платок", Артикул="ППБ-23",
                                   #Год_Создания="---",
                            #Материал="Шерсть", Техника="---", Примечание="Серия Четыре праздника",
                                   #Фотография="![esk-plat-zvezd-2032](static/esk-plat-prazd-3.jpg)", Размер="---"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Третий праздник: вариант 1", Вид_Изделия="Шаль", Артикул="ППБ-23",
                                   Год_Создания="---",
                            Материал="Шерсть", Техника="---", Примечание="Серия Четыре праздника",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppb-23-11.JPG)", Размер="---"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Третий праздник: вариант 2", Вид_Изделия="Шаль", Артикул="ППБ-23",
                                   Год_Создания="---",
                            Материал="Шерсть", Техника="---", Примечание="Серия Четыре праздника",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppb-23-22.jpg)", Размер="---"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Третий праздник: вариант 3", Вид_Изделия="Шаль", Артикул="ППБ-23",
                                   Год_Создания="---",
                            Материал="Шерсть", Техника="---", Примечание="Серия Четыре праздника",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppb-23-33.JPG)", Размер="---"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Третий праздник: вариант 4", Вид_Изделия="Шаль", Артикул="ППБ-23",
                                   Год_Создания="---",
                            Материал="Шерсть", Техника="---", Примечание="Серия Четыре праздника",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppb-23-44.JPG)", Размер="---"),
#PlatochnaBazaNew(Название="Ветерок 3", Вид_Изделия="Рисунок шали", Артикул="---",
                                   #Год_Создания="1955",
                                   #Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   #Фотография="![esk-plat-zvezd-2032](static/esk-plat-veter.png)", Размер="79на79"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Ветерок", Вид_Изделия="Эскиз платка", Артикул="№ 202",
                                   Год_Создания="1955",
                            Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-veter2-202.jpg)", Размер="79на79"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Ветерок: вариант 1", Вид_Изделия="Платок", Артикул="ППХ-2",
                                   Год_Создания="---",
                            Материал="Хлопок", Техника="---", Примечание="на основе крока № 202 с розами и ромашками",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-veterok1.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Ветерок: вариант 2", Вид_Изделия="Платок", Артикул="ППХ-2",
                                   Год_Создания="---",
                            Материал="Хлопок", Техника="---", Примечание="на основе крока № 202 с розами и ромашками",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-veterok2.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Ветерок: вариант 3", Вид_Изделия="Платок", Артикул="ППХ-2",
                                   Год_Создания="---",
                            Материал="Хлопок", Техника="---", Примечание="на основе крока № 202 с розами и ромашками",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-pph-2-1.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Ветерок: вариант 4", Вид_Изделия="Платок", Артикул="ППХ-2",
                                   Год_Создания="---",
                            Материал="Хлопок", Техника="---", Примечание="на основе крока № 202 с розами и ромашками",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-pph-2-2.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Ветерок: вариант 5", Вид_Изделия="Платок", Артикул="ППХ-2",
                                   Год_Создания="---",
                            Материал="Хлопок", Техника="---", Примечание="на основе крока № 202 с розами и ромашками",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-pph-2-3.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Ветерок 2", Вид_Изделия="Эскиз платка", Артикул="№ 2098",
                                   Год_Создания="1976",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-veter-2098.png)", Размер="93на93"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Розы и ромашки: вариант 1", Вид_Изделия="Эскиз платка", Артикул="ППБ-16",
                                   Год_Создания="1967",
                                   Материал="Шерсть", Техника="___", Примечание="___",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppb-16-1.JPG)", Размер="---"),
#PlatochnaBazaNew(Название="Розы и ромашки: вариант 2", Вид_Изделия="Эскиз платка", Артикул="ППБ-16",
                                   #Год_Создания="1967",
                                   #Материал="Шерсть", Техника="___", Примечание="___",
                                   #Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppb-16-2.jpg)", Размер="93на93"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Розы и ромашки: вариант 2", Вид_Изделия="Платок", Артикул="ППБ-16",
                                   Год_Создания="1967",
                                   Материал="Шерсть", Техника="___", Примечание="___",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppb-16-3.jpg)", Размер="---"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Розы и ромашки", Вид_Изделия="Платок", Артикул="---",
                                   Год_Создания="1967",
                            Материал="Хлопок", Техника="---", Примечание="---",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-rozyromashki.jpg)", Размер="---"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Без названия 5", Вид_Изделия="Эскиз платка", Артикул="№ 2136",
                                   Год_Создания="1975",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-2136.jpg)", Размер="60,5на61"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Букет", Вид_Изделия="Эскиз платка", Артикул="№ 1116",
                                   Год_Создания="1968",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-buket-1116.jpg)", Размер="61.5на61.5"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Букет: вариант 1", Вид_Изделия="Платок", Артикул="ППФ-4",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="на основе кроков 1116 и 2136",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-buket-1.jpg)", Размер="95на95"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Букет: вариант 2", Вид_Изделия="Платок", Артикул="ППФ-5",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="на основе кроков 1116 и 2136",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-buket-2.jpg)", Размер="95на95"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Букет: вариант 3", Вид_Изделия="Платок", Артикул="ППФ-5",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="на основе кроков 1116 и 2136",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-buket-3.jpg)", Размер="95на95"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Букет: вариант 4", Вид_Изделия="Платок", Артикул="ППФ-5",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="на основе кроков 1116 и 2136",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppf-4-1.JPG)", Размер="95на95"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Букет: вариант 5", Вид_Изделия="Платок", Артикул="ППФ-5",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="на основе кроков 1116 и 2136",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppf-4-2.JPG)", Размер="95на95"),
#PlatochnaBazaNew(Название="Сирень", Вид_Изделия="Эскиз платка", Артикул="№ 1915",
                                   #Год_Создания="1974",
                                   #Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   #Фотография="![esk-plat-zvezd-2032](static/esk-plat-siren-1915.png)", Размер="94на96"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Венок", Вид_Изделия="Рисунок шали", Артикул="---",
                                   Год_Создания="1967",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-shawl-venok.png)", Размер="89.5на89.5"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППК-77", Вид_Изделия="Шаль", Артикул="---",
                                   Год_Создания="---",
                                   Материал="Хлопок", Техника="---", Примечание="на основе крока Венок 1967 года",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppk-77.jpg)", Размер="150на148"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Без названия 6", Вид_Изделия="Эскиз шали", Артикул="№ 1076",
                                   Год_Создания="1950-e",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-shawl-1076.png)", Размер="84на87.5"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППБ-25: вариант 1", Вид_Изделия="Шаль", Артикул="ППБ-25",
                                   Год_Создания="---",
                                   Материал="Бумага", Техника="---", Примечание="На основе эскиза № 1076",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppb-25.jpg)", Размер="148на148"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППБ-25: вариант 2", Вид_Изделия="Шаль", Артикул="ППБ-25",
                                   Год_Создания="---",
                                   Материал="Бумага", Техника="---", Примечание="На основе эскиза № 1076",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppb-25-2.JPG)", Размер="148на148"),
##PlatochnaBazaNew(Название="ППБ-25", Вид_Изделия="Шаль", Артикул="ППБ-25",
                                   #Год_Создания="---",
                                   #Материал="Шерсть", Техника="---", Примечание="На основе эскиза № 1076",
                                   #Фотография="![esk-plat-zvezd-2032](static/esk-plat-1076-1.JPG)", Размер="148на148"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Эспарцет", Вид_Изделия="Эскиз платка", Артикул="№ 1598",
                                   Год_Создания="---",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-esparset-1350a.jpg)", Размер="---"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Эспарцет 2", Вид_Изделия="Эскиз платка", Артикул="№ 1350",
                                   Год_Создания="1968",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-esparset-1598.jpg)", Размер="96на92.5"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Эспарцет 2: вариант 1", Вид_Изделия="Шаль", Артикул="ППХ-43",
                                   Год_Создания="---",
                                   Материал="Хлопок", Техника="---", Примечание="---",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-pph-43-1.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Эспарцет 2: вариант 2", Вид_Изделия="Шаль", Артикул="ППХ-43",
                                   Год_Создания="---",
                                   Материал="Хлопок", Техника="---", Примечание="---",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-pph-43-2.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Эспарцет 2: вариант 3", Вид_Изделия="Шаль", Артикул="ППХ-43",
                                   Год_Создания="---",
                                   Материал="Хлопок", Техника="---", Примечание="---",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-pph-43-3.JPG)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Эспарцет 2: вариант 1", Вид_Изделия="Шаль", Артикул="ППБ-19",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="---",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppb-19-1.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Эспарцет 2: вариант 2", Вид_Изделия="Шаль", Артикул="ППБ-19",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="---",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppb-19-2.JPG)", Размер="150на150"),
#PlatochnaBazaNew(Название="Эспарцет: вариант 2", Вид_Изделия="Платок", Артикул="---",
                                   #Год_Создания="1970-е",
                                   #Материал="Хлопок", Техника="---", Примечание="Городковская фабрика",
                                   #Фотография="![esk-plat-zvezd-2032](static/esk-plat-esparset-2.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Эспарсет круговой", Вид_Изделия="Эскиз платка", Артикул="№ 1540",
                                   Год_Создания="1972",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-lilija-1540.jpg)", Размер="61на61"),
#PlatochnaBazaNew(Название="ППФ-34: вариант 1", Вид_Изделия="Эскиз платка", Артикул="---",
                                   #Год_Создания="1972",
                                   #Материал="Шерсть", Техника="Гуашь", Примечание="круговой эспарсет и лилия",
                                   #Фотография="![esk-plat-zvezd-2032](static/esk-plat-esparset-krug-1.jpg)", Размер="96на96"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППФ-34: вариант 1", Вид_Изделия="Платок", Артикул="---",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="круговой эспарсет и лилия",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-esparset-krug-2.jpg)", Размер="96на96"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППФ-34: вариант 2", Вид_Изделия="Платок", Артикул="---",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="круговой эспарсет и лилия",
                                   Фотография="![esk-plat-esparset-krug-1](static/esk-plat-esparset-krug-3.jpg)", Размер="96на96"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Тюльпан", Вид_Изделия="Эскиз платка", Артикул="---",
                                   Год_Создания="---",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-tulp.jpg)", Размер="---"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Тюльпаны и хризантемы: вариант 1", Вид_Изделия="Шаль", Артикул="ППБ-17",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="на основе крока Тюльпан",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-tulp-1.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Тюльпаны и хризантемы: вариант 2", Вид_Изделия="Шаль", Артикул="ППБ-17",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="на основе крока Тюльпан",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-tulp-2.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Тюльпаны и хризантемы: вариант 3", Вид_Изделия="Шаль", Артикул="ППБ-17",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="на основе крока Тюльпан",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppb-17-1.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Тюльпаны и хризантемы: вариант 4", Вид_Изделия="Шаль", Артикул="ППБ-17",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="на основе крока Тюльпан",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppb-17-2.jpg)", Размер="150на150"),
#PlatochnaBazaNew(Название="ППБ-17: вариант 3", Вид_Изделия="Шаль", Артикул="ППБ-17",
                                   #Год_Создания="---",
                                   #Материал="Шерсть", Техника="---", Примечание="---",
                                   #Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppb-17-3.jpg)", Размер="150на150"),
#PlatochnaBazaNew(Название="ППБ-17: вариант 4", Вид_Изделия="Шаль", Артикул="ППБ-17",
                                   #Год_Создания="---",
                                   #Материал="Шерсть", Техника="---", Примечание="---",
                                   #Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppb-17-4.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Голубые ирисы", Вид_Изделия="Эскиз платка", Артикул="№ 197",
                                   Год_Создания="1940",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-golub-irisy-2.jpg)", Размер="77на94"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Голубые ирисы 1: вариант 1", Вид_Изделия="Шаль", Артикул="ППГ-13",
                                   Год_Создания="Неизвестно",
                                   Материал="Шерсть", Техника="---", Примечание="8 букетов по кругу с цветочной каймой: ирисы, георгины, гирлянды",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppg-13-1.jpg)", Размер="146на146"),
#PlatochnaBazaNew(Название="Голубые ирисы 1: вариант 1", Вид_Изделия="Платок", Артикул="---",
                                   #Год_Создания="Неизвестно",
                                   #Материал="Шерсть", Техника="---", Примечание="---",
                                   #Фотография="![esk-plat-zvezd-2032](static/esk-plat-golub-lil-2.jpg)", Размер="150на150"),
#PlatochnaBazaNew(Название="Голубые ирисы 1: вариант 2", Вид_Изделия="Платок", Артикул="---",
                                   #Год_Создания="Неизвестно",
                                   #Материал="Шерсть", Техника="---", Примечание="---",
                                   #Фотография="![esk-plat-zvezd-2032](static/esk-plat-golub-lil-3.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Голубые ирисы 1: вариант 2", Вид_Изделия="Шаль", Артикул="ППГ-13",
                                   Год_Создания="Неизвестно",
                                   Материал="Шерсть", Техника="---", Примечание="8 букетов по кругу с цветочной каймой: ирисы, георгины, гирлянды",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-golub-lil-4.jpg)", Размер="146на146"),
#PlatochnaBazaNew(Название="Голубые ирисы 1: вариант 5", Вид_Изделия="Платок", Артикул="ППГ-13",
                                   #Год_Создания="Неизвестно",
                                   #Материал="Шерсть", Техника="---", Примечание="8 букетов по кругу с цветочной каймой: ирисы, георгины, гирлянды",
                                   #Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppg-13-2.jpg)", Размер="146на146"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Голубые ирисы 1: вариант 3", Вид_Изделия="Шаль", Артикул="ППГ-13",
                                   Год_Создания="Неизвестно",
                                   Материал="Шерсть", Техника="---", Примечание="8 букетов по кругу с цветочной каймой: ирисы, георгины, гирлянды",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppg-13-3.jpg)", Размер="146на146"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Голубые ирисы 2", Вид_Изделия="Шаль", Артикул="ППГ-14",
                                   Год_Создания="Неизвестно",
                                   Материал="Шерсть", Техника="---", Примечание="с георгинами и ирисами в букетах (версия ППГ_13 с пустым средником)",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppg-14.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Голубые ирисы 3: вариант 1", Вид_Изделия="Платок", Артикул="ППФ-1",
                                   Год_Создания="Неизвестно",
                                   Материал="Шерсть", Техника="---", Примечание="---",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-golub-irisy.JPG)", Размер="95на95"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Голубые ирисы 3: вариант 2", Вид_Изделия="Платок", Артикул="ППФ-1",
                                   Год_Создания="Неизвестно",
                                   Материал="Шерсть", Техника="---", Примечание="---",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppf-1-1.jpg)", Размер="95на95"),
#PlatochnaBazaNew(Название="Голубые ирисы 3", Вид_Изделия="Платок", Артикул="ППГ-14",
                                   #Год_Создания="Неизвестно",
                                   #Материал="Шерсть", Техника="---", Примечание="с георгинами и ирисами в букетах (версия ППГ_13 с пустым средником)",
                                   #Фотография="![esk-plat-zvezd-2032](static/esk-plat-golub-lil-1.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Кайма 2", Вид_Изделия="Эскиз платка", Артикул="№ 1713",
                                   Год_Создания="1977",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-kayma-1713.jpg)", Размер="61.5на61.5"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППФ-9", Вид_Изделия="Платок", Артикул="ППФ-9",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppf-9-1.jpg)", Размер="96на96"),
#PlatochnaBazaNew(Название="ППФ-9", Вид_Изделия="Платок", Артикул="ППФ-9",
                                   #Год_Создания="---",
                                   #Материал="Шерсть", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   #Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppf-9-2.JPG)", Размер="96на96"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Колокольчик", Вид_Изделия="Эскиз платка", Артикул="---",
                                   Год_Создания="1967",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-kolokolchik.jpg)", Размер="57на59"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Колокольчик", Вид_Изделия="Платок", Артикул="---",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="на основе крока 1967-го года",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-kolokolchik-1.JPG)", Размер="95на95"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Ромашки", Вид_Изделия="Рисунок шали", Артикул="№ 1005",
                                   Год_Создания="1967",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-shawl-romash-1005.png)", Размер="85на85"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППГ-17: вариант 1", Вид_Изделия="Шаль", Артикул="ППГ-17",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="с широкой гирляндой с георгинами и вплетёнными в неё ромашковыми букетиками",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppg-17-1.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППГ-17: вариант 2", Вид_Изделия="Шаль", Артикул="ППГ-17",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="с широкой гирляндой с георгинами и вплетёнными в неё ромашковыми букетиками",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppg-17-2.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Ромашки 2", Вид_Изделия="Эскиз платка", Артикул="№ 1669",
                                   Год_Создания="1969",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-romasky-1669.jpg)", Размер="61на61"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППФ-13", Вид_Изделия="Платок", Артикул="---",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="На основе крока Ромашки 2",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-romasky-1.jpg)", Размер="95на95"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Розы: вариант 1", Вид_Изделия="Платок", Артикул="ППБ-14",
                                   Год_Создания="1969",
                                   Материал="Шерсть", Техника="Набойка", Примечание="---",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-rozy-1.jpg)", Размер="140на140"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Розы: вариант 2", Вид_Изделия="Платок", Артикул="ППБ-14",
                                   Год_Создания="1969",
                                   Материал="Шерсть", Техника="Набойка", Примечание="---",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-rozy-2.jpg)", Размер="140на140"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Розы: вариант 3", Вид_Изделия="Платок", Артикул="ППБ-14",
                                   Год_Создания="1969",
                                   Материал="Шерсть", Техника="Набойка", Примечание="---",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-rozy-3.jpg)", Размер="125на125"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Розы: вариант 4", Вид_Изделия="Платок", Артикул="ППБ-14",
                                   Год_Создания="1969",
                                   Материал="Шерсть", Техника="Набойка", Примечание="---",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppb-14-3.jpg)", Размер="140на140"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Маки", Вид_Изделия="Эскиз платка", Артикул="№ 1711",
                                   Год_Создания="1972",
                 Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-maki-1711.jpg)", Размер="89на88.5"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППГ-12: вариант 1", Вид_Изделия="Шаль", Артикул="ППГ-12",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="Любовь и голуби: Не пойду",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-maki-1.jpg)", Размер="146на146"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППГ-12: вариант 2", Вид_Изделия="Шаль", Артикул="ППГ-12",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="Любовь и голуби: Не пойду",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-maki-2.jpg)", Размер="146на146"),
#PlatochnaBazaNew(Название="ППГ-12: вариант 3", Вид_Изделия="Платок", Артикул="---",
                                   #Год_Создания="---",
                                   #Материал="Шерсть", Техника="---", Примечание="Любовь и голуби: Не пойду",
                                   #Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppg-12-1.jpg)", Размер="146на146"),
#PlatochnaBazaNew(Название="ППГ-12: вариант 4", Вид_Изделия="Платок", Артикул="---",
                                   #Год_Создания="---",
                                   #Материал="Шерсть", Техника="---", Примечание="Любовь и голуби: Не пойду",
                                   #Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppg-12-2.jpg)", Размер="146на146"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППГ-12: вариант 3", Вид_Изделия="Шаль", Артикул="ППГ-12",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="Любовь и голуби: Не пойду",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppg-12-3.jpg)", Размер="146на146"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППГ-12: вариант 4", Вид_Изделия="Шаль", Артикул="ППГ-12",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="Любовь и голуби: Не пойду",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppg-12-4.jpg)", Размер="146на146"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Мак", Вид_Изделия="Эскиз платка", Артикул="№ 1714",
                                   Год_Создания="1972",
                 Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-mak-1714.jpg)", Размер="61.5на62"),
#PlatochnaBazaNew(Название="Маки: вариант 1", Вид_Изделия="Платок", Артикул="ППБ-13",
                                   #Год_Создания="---",
                 #Материал="Шерсть", Техника="---", Примечание="с узором из очень крупных маков",
                                   #Фотография="![esk-plat-zvezd-2032](static/esk-plat-krupmaki-1.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Маки: вариант 1", Вид_Изделия="Платок", Артикул="ППБ-13",
                                   Год_Создания="---",
                 Материал="Шерсть", Техника="---", Примечание="с узором из очень крупных маков",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppb-13-1.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Маки: вариант 2", Вид_Изделия="Платок", Артикул="ППБ-13",
                                   Год_Создания="---",
                 Материал="Шерсть", Техника="---", Примечание="с узором из очень крупных маков",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppb-13-2.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Маки: вариант 3", Вид_Изделия="Платок", Артикул="ППБ-13",
                                   Год_Создания="---",
                 Материал="Шерсть", Техника="---", Примечание="с узором из очень крупных маков",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppb-13-3.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Маки: вариант 4", Вид_Изделия="Платок", Артикул="ППБ-13",
                                   Год_Создания="---",
                 Материал="Шерсть", Техника="---", Примечание="с узором из очень крупных маков",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppb-13-4.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Маки: вариант 5", Вид_Изделия="Платок", Артикул="ППБ-13",
                                   Год_Создания="---",
                 Материал="Шерсть", Техника="---", Примечание="с узором из очень крупных маков",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppb-13-5.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Маки: вариант 6", Вид_Изделия="Платок", Артикул="ППБ-13",
                                   Год_Создания="---",
                 Материал="Шерсть", Техника="---", Примечание="с узором из очень крупных маков",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppb-13-6.jpg)", Размер="150на150"),
#PlatochnaBazaNew(Название="Маки крупные 2", Вид_Изделия="Платок", Артикул="---",
                                   #Год_Создания="---",
                 #Материал="Шерсть", Техника="---", Примечание="---",
                                   #Фотография="![esk-plat-zvezd-2032](static/esk-plat-krupmaki-2.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППФ-113", Вид_Изделия="Платок", Артикул="---",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="Узор с пышными розами и ромашками",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-rozromashki.jpg)", Размер="90на90"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППФ-2: вариант 1", Вид_Изделия="Платок", Артикул="ППФ-2",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="Розы, георгины и ромашки",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-rozygeorgromashki.jpg)", Размер="90на90"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППФ-2: вариант 2", Вид_Изделия="Платок", Артикул="ППФ-2",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="Розы, георгины и ромашки",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppf-2-2.jpg)", Размер="90на90"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Кайма вариации", Вид_Изделия="Платок", Артикул="---",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="Вариации рисунка с отдельными деталями крока кайма",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-kayma-1.jpg)", Размер="---"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Розы и колокольчики: вариант 1", Вид_Изделия="Шаль", Артикул="ППБ-18",
                                   Год_Создания="1969",
                                   Материал="Шерсть", Техника="---", Примечание="Рисунок с колокольчиками",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-kolokolchik-11.jpg)", Размер="145на145"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Розы и колокольчики: вариант 2", Вид_Изделия="Шаль", Артикул="ППБ-18",
                                   Год_Создания="1969",
                                   Материал="Шерсть", Техника="---", Примечание="Рисунок с колокольчиками",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-kolokolchik-22.jpg)", Размер="145на145"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Розы и колокольчики: вариант 3", Вид_Изделия="Шаль", Артикул="ППБ-18",
                                   Год_Создания="1969",
                                   Материал="Шерсть", Техника="---", Примечание="Рисунок с колокольчиками",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppb-18-1.jpg)", Размер="145на145"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="С гирляндой", Вид_Изделия="Шаль", Артикул="---",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="Рисунок с широкой гирляндой с георгинами и вплетёнными в неё ромашковыми букетиками",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-georgingirl.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППГ-155: вариант 1", Вид_Изделия="Шаль", Артикул="ППБ-15",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="Ручная набойка", Примечание="с цветочным мотивом с маками и ромашками, украшенном двумя гирляндами",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppg-155-1.jpg)", Размер="---"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППГ-155: вариант 2", Вид_Изделия="Шаль", Артикул="ППБ-15",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="Ручная набойка", Примечание="с цветочным мотивом с маками и ромашками, украшенном двумя гирляндами",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppg-155-2.jpg)", Размер="---"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППБ-15: вариант 1", Вид_Изделия="Шаль", Артикул="ППБ-15",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="Ручная набойка", Примечание="узор с тюльпанами и сиренью",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-tulrozsiren-1.jpg)", Размер="148на148"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППБ-15: вариант 2", Вид_Изделия="Шаль", Артикул="ППБ-15",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="Ручная набойка", Примечание="узор с тюльпанами и сиренью",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-tulrozsiren-2.jpg)", Размер="148на148"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППБ-15: вариант 3", Вид_Изделия="Шаль", Артикул="ППБ-15",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="Ручная набойка", Примечание="узор с тюльпанами и сиренью",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppb-15-3.jpg)", Размер="148на148"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Маки, розы, ирисы", Вид_Изделия="Шаль", Артикул="---",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="Рисунок с цветочным мотивом с розами, маками и ирисами",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-makroziris.jpg)", Размер="130на130"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППХ-120: вариант 1", Вид_Изделия="Шаль", Артикул="ППХ-120",
                                   Год_Создания="---",
                                   Материал="Хлопок", Техника="---", Примечание="с пышной гирляндой по кайме и веточками цветущих хризантем в среднике",
                                   Фотография="![esk-plat-rusuzor](static/esk-plat-pph-120-1.JPG)", Размер="125на125"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППХ-120: вариант 2", Вид_Изделия="Шаль", Артикул="ППХ-120",
                                   Год_Создания="---",
                                   Материал="Хлопок", Техника="---", Примечание="с пышной гирляндой по кайме и веточками цветущих хризантем в среднике",
                                   Фотография="![esk-plat-rusuzor](static/esk-plat-pph-120-2.jpg)", Размер="125на125"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППХ-82", Вид_Изделия="Шаль", Артикул="ППХ-82",
                                   Год_Создания="---",
                                   Материал="Хлопок", Техника="Ручная набойка", Примечание="с ромашкой из цветочных гирлянд в среднике",
                                   Фотография="![esk-plat-rusuzor](static/esk-plat-pph-82.JPG)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППХ-58: вариант 1", Вид_Изделия="Шаль", Артикул="ППХ-58",
                                   Год_Создания="---",
                                   Материал="Хлопок", Техника="---", Примечание="---",
                                   Фотография="![esk-plat-rusuzor](static/esk-plat-pph-58-1.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППХ-58: вариант 2", Вид_Изделия="Шаль", Артикул="ППХ-58",
                     Год_Создания="---",
                     Материал="Хлопок", Техника="---", Примечание="---",
                     Фотография="![esk-plat-rusuzor](static/esk-plat-pph-58-22.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППХ-17: вариант 1", Вид_Изделия="Шаль", Артикул="ППХ-17",
                     Год_Создания="---",
                     Материал="Хлопок", Техника="---", Примечание="с цветочным мотивом клумба",
                     Фотография="![esk-plat-rusuzor](static/esk-plat-pph-17-1.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППХ-17: вариант 2", Вид_Изделия="Шаль", Артикул="ППХ-17",
                     Год_Создания="---",
                     Материал="Хлопок", Техника="---", Примечание="с цветочным мотивом клумба",
                     Фотография="![esk-plat-rusuzor](static/esk-plat-pph-17-2.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППХ-17: вариант 3", Вид_Изделия="Шаль", Артикул="ППХ-17",
                     Год_Создания="---",
                     Материал="Хлопок", Техника="---", Примечание="с цветочным мотивом клумба",
                     Фотография="![esk-plat-rusuzor](static/esk-plat-pph-17-3.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППХ-17: вариант 4", Вид_Изделия="Шаль", Артикул="ППХ-17",
                     Год_Создания="---",
                     Материал="Хлопок", Техника="---", Примечание="с цветочным мотивом клумба",
                     Фотография="![esk-plat-rusuzor](static/esk-plat-pph-17-4.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППХ-17: вариант 5", Вид_Изделия="Шаль", Артикул="ППХ-17",
                     Год_Создания="---",
                     Материал="Хлопок", Техника="---", Примечание="с цветочным мотивом клумба",
                     Фотография="![esk-plat-rusuzor](static/esk-plat-pph-17-5.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППХ-54", Вид_Изделия="Шаль", Артикул="ППХ-54",
                     Год_Создания="---",
                     Материал="Хлопок", Техника="---", Примечание="Пара с ППБ-26",
                     Фотография="![esk-plat-rusuzor](static/esk-plat-pph-54-1.JPG)", Размер="130на130"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППБ-26: вариант 1", Вид_Изделия="Шаль", Артикул="ППБ-26",
                     Год_Создания="---",
                     Материал="Шерсть", Техника="---", Примечание="в узоре розы, маки и ирисы",
                     Фотография="![esk-plat-rusuzor](static/esk-plat-ppb-26-1.jpg)", Размер="130на130"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППБ-26: вариант 2", Вид_Изделия="Шаль", Артикул="ППБ-26",
                     Год_Создания="---",
                     Материал="Шерсть", Техника="---", Примечание="в узоре розы, маки и ирисы",
                     Фотография="![esk-plat-rusuzor](static/esk-plat-ppb-26-2.jpg)", Размер="130на130"),
#PlatochnaBazaNew(Название="Гортензия и роза", Вид_Изделия="Шаль", Артикул="---",
                                   #Год_Создания="---",
                                   #Материал="Шерсть", Техника="---", Примечание="Узор с пышными розами и веточками цветущей гортензии",
                                   #Фотография="![esk-plat-zvezd-2032](static/esk-plat-gortroza.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППБ-189: вариант 1", Вид_Изделия="Шаль", Артикул="ППБ-189",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="Узор с пышными розами и веточками цветущей гортензии",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppb-189-1.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППБ-189: вариант 2", Вид_Изделия="Шаль", Артикул="ППБ-189",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="Узор с пышными розами и веточками цветущей гортензии",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppb-189-2.jpg)", Размер="150на150"),
#PlatochnaBazaNew(Название="ППБ-31: вариант 1:", Вид_Изделия="Шаль", Артикул="ППБ-31",
                                   #Год_Создания="---",
                                   #Материал="Шерсть", Техника="Ручная набойка", Примечание="с цветочным мотивом с розами. мальвой и пышными астрами",
                                   #Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppb-31-1.JPG)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППБ-31: вариант 1", Вид_Изделия="Шаль", Артикул="ППБ-31",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="Ручная набойка", Примечание="с цветочным мотивом с розами. мальвой и пышными астрами",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-ppb-31-2.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППХ-57", Вид_Изделия="Шаль", Артикул="ППХ-57",
                                   Год_Создания="---",
                                   Материал="Хлопок", Техника="---", Примечание="с кустами роз",
                                   Фотография="![esk-plat-rusuzor](static/esk-plat-pph-57.JPG)", Размер="145на145"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППХ-60: вариант 1", Вид_Изделия="Шаль", Артикул="ППХ-60",
                                   Год_Создания="---",
                                   Материал="Хлопок", Техника="---", Примечание="с характерными ромашками",
                                   Фотография="![esk-plat-rusuzor](static/esk-plat-pph-60-1.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППХ-60: вариант 2", Вид_Изделия="Шаль", Артикул="ППХ-60",
                                   Год_Создания="---",
                                   Материал="Хлопок", Техника="---", Примечание="с характерными ромашками",
                                   Фотография="![esk-plat-rusuzor](static/esk-plat-pph-60-2.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППБ-188: вариант 1", Вид_Изделия="Шаль", Артикул="ППБ-188",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="с узнаваемым цветочным мотивом ГЕОРГИНЫ с ромашками",
                                   Фотография="![esk-plat-rusuzor](static/esk-plat-ppb-188-11.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППБ-188: вариант 2", Вид_Изделия="Шаль", Артикул="ППБ-188",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="с узнаваемым цветочным мотивом ГЕОРГИНЫ с ромашками",
                                   Фотография="![esk-plat-rusuzor](static/esk-plat-ppb-188-22.jpg)", Размер="150на150"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="ППБ-188: вариант 3", Вид_Изделия="Шаль", Артикул="ППБ-188",
                                   Год_Создания="---",
                                   Материал="Шерсть", Техника="---", Примечание="с узнаваемым цветочным мотивом ГЕОРГИНЫ с ромашками",
                                   Фотография="![esk-plat-rusuzor](static/esk-plat-ppb-188-33.jpg)", Размер="150на150"),
######################################################################
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Гирлянда", Вид_Изделия="Эскиз платка", Артикул="№ 2138",
                                   Год_Создания="1977",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-girl-2138.jpg)", Размер="56на56"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Золотистый", Вид_Изделия="Эскиз платка", Артикул="№ 206",
                                   Год_Создания="1956",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-zolot-206.png)", Размер="89на90"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Киртензия", Вид_Изделия="Рисунок шали", Артикул="№ 1462",
                                   Год_Создания="1970",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-shawl-kirtenz-1462.png)", Размер="96на93"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Без названия 7", Вид_Изделия="Рисунок шали", Артикул="№ 289",
                                   Год_Создания="1950-е",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-shawl-289.png)", Размер="84.5на96"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Без названия 8", Вид_Изделия="Рисунок шали", Артикул="№ 194",
                                   Год_Создания="1960-е",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-shawl-194.png)", Размер="77на89"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Без названия 9", Вид_Изделия="Эскиз платка", Артикул="№ 163",
                                   Год_Создания="1947",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-1947.png)", Размер="72на86.5"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Тюльпан 2", Вид_Изделия="Эскиз платка", Артикул="---",
                                   Год_Создания="1970",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-shawl-tulpan.png)", Размер="85.5на87.5"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Георгин-72", Вид_Изделия="Эскиз платка", Артикул="№ 1715",
                                   Год_Создания="1972",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-georgin72-1715.png)", Размер="60на57.5"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Яблонька", Вид_Изделия="Эскиз платка", Артикул="№ 1569",
                                   Год_Создания="1973",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-jablonja-1569.png)", Размер="56на60"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Без названия 10", Вид_Изделия="Эскиз платка", Артикул="№ 1949",
                                   Год_Создания="1975",
                                   Материал="Бумага", Техника="---", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-1949.jpg)", Размер="56на56.5"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Грунтовый с низком", Вид_Изделия="Эскиз платка", Артикул="№ 2137",
                                   Год_Создания="1977",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-grunt-sniz-2137.jpg)", Размер="79.5на84.5"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Гвоздика", Вид_Изделия="Эскиз платка", Артикул="№ 1541",
                                   Год_Создания="1977",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-gvozdika-1541.jpg)", Размер="61.5на59"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Незабудка", Вид_Изделия="Эскиз платка", Артикул="№ 1769",
                                   Год_Создания="1973",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-nezab-1769.jpg)", Размер="61на59.5"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Венок 2", Вид_Изделия="Эскиз платка", Артикул="---",
                                   Год_Создания="1981",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-venok.jpg)", Размер="85на84"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Без названия 11", Вид_Изделия="Эскиз платка", Артикул="№ 224",
                                   Год_Создания="1960",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-224.jpg)", Размер="55на55"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Ирис", Вид_Изделия="Эскиз платка", Артикул="№ 1805",
                                   Год_Создания="1969",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-iris-1805.jpg)", Размер="60на56,5"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Ирис 2", Вид_Изделия="Платок", Артикул="№ 2035",
                                   Год_Создания="1976",
                 Материал="Шерсть", Техника="---", Примечание="---",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-iris-2035.jpg)", Размер="90на89"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Пруженка", Вид_Изделия="Эскиз платка", Артикул="---",
                                   Год_Создания="1968",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-shawl-pruzhenka.png)", Размер="85на85"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Осенний-73", Вид_Изделия="Эскиз платка", Артикул="№ 1811",
                                   Год_Создания="---",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-osen73-1811.jpg)", Размер="---"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Маки-69", Вид_Изделия="Эскиз платка", Артикул="---",
                                   Год_Создания="---",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-maki-69.jpg)", Размер="---"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Сирень", Вид_Изделия="Эскиз платка", Артикул="№ 1621",
                                   Год_Создания="---",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-siren-1621-1.jpg)", Размер="---"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Без названия 12", Вид_Изделия="Эскиз платка", Артикул="№ 1813",
                                   Год_Создания="---",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-1813-1.jpg)", Размер="---"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Ромашки-73", Вид_Изделия="Эскиз платка", Артикул="---",
                                   Год_Создания="---",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-1013-romaski-73.jpg)", Размер="---"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Незабудка 2", Вид_Изделия="Эскиз платка", Артикул="---",
                                   Год_Создания="---",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-nezab-1570.jpg)", Размер="---"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Ирис 2", Вид_Изделия="Эскиз платка", Артикул="---",
                                   Год_Создания="---",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-iris-1880.jpg)", Размер="---"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Без названия 13", Вид_Изделия="Эскиз платка", Артикул="№ 2073",
                                   Год_Создания="---",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-2073.jpg)", Размер="---"),
######################################################################
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Букет 2", Вид_Изделия="Эскиз платка", Артикул="№ 1913",
                                   Год_Создания="1972",
                 Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-buket-1913.jpg)", Размер="89на92"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Сирень 2", Вид_Изделия="Эскиз платка", Артикул="№ 1915",
                                   Год_Создания="1974",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-siren-1915.png)", Размер="94на97"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Без названия 14", Вид_Изделия="Рисунок шали", Артикул="№ 299",
                                   Год_Создания="1962",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-shawl-299.png)", Размер="84.5на84.5"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Без названия 15", Вид_Изделия="Эскиз платка", Артикул="№ 291",
                                   Год_Создания="---",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-291.jpg)", Размер="---"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Без названия 16", Вид_Изделия="Эскиз платка", Артикул="№ 227",
                                   Год_Создания="---",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-227.jpg)", Размер="---"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Незабудки", Вид_Изделия="Эскиз платка", Артикул="№ 213",
                                   Год_Создания="---",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-nezab-213.jpg)", Размер="---"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Без названия 17", Вид_Изделия="Рисунок шали", Артикул="№ 2271",
                                   Год_Создания="1961",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-shawl-2271-1.png)", Размер="82.5на95"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Гирлянды", Вид_Изделия="Эскиз платка", Артикул="№ 244",
                                   Год_Создания="1957",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-girl-244.jpg)", Размер="83.5на83"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Гирлянды 2", Вид_Изделия="Эскиз платка", Артикул="№ 197",
                                   Год_Создания="1959",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-girl-197.jpg)", Размер="83на89"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Без названия 18", Вид_Изделия="Рисунок шали", Артикул="---",
                                   Год_Создания="1955",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-shawl-1955.png)", Размер="88.5на90"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Без названия 19", Вид_Изделия="Рисунок шали", Артикул="№ 243",
                                   Год_Создания="1960-е",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-243.png)", Размер="84.5на94.5"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Безземельный 53", Вид_Изделия="Эскиз шали", Артикул="---",
                                   Год_Создания="1953",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-shawl-bezzemel-53.png)", Размер="72.5на83"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Нежность", Вид_Изделия="Эскиз платка", Артикул="№ 206",
                                   Год_Создания="1954",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-neznost-206.jpg)", Размер="55на55"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Весенний", Вид_Изделия="Эскиз платка", Артикул="---",
                                   Год_Создания="1958",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-vesn.png)", Размер="87на87"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Папоротник", Вид_Изделия="Эскиз платка", Артикул="№ 245",
                                   Год_Создания="Неизвестно",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-paporot-245.png)", Размер="86на86"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Без названия 19", Вид_Изделия="Эскиз шали", Артикул="№ 271",
                                   Год_Создания="1958",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-shawl-271.png)", Размер="70на80"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Без названия 20", Вид_Изделия="Эскиз платка", Артикул="№ 214",
                                   Год_Создания="1959",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-214.png)", Размер="84на90"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Без названия 21", Вид_Изделия="Рисунок шали", Артикул="№ 189",
                                   Год_Создания="1960-e",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-shawl-189.png)", Размер="78на83"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Без названия 22", Вид_Изделия="Рисунок шали", Артикул="№ 323",
                                   Год_Создания="1960-е",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-shawl-323.png)", Размер="84.5на86"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Без названия 23", Вид_Изделия="Эскиз шали", Артикул="№ 304",
                                   Год_Создания="1960",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-shawl-304.png)", Размер="84.5на80"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Без названия 24", Вид_Изделия="Эскиз платка", Артикул="№ 1670",
                                   Год_Создания="---",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-1670-1.jpg)", Размер="---"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Без названия 25", Вид_Изделия="Эскиз платка", Артикул="№ 239",
                                   Год_Создания="---",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-239.jpg)", Размер="---"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Хризантемы", Вид_Изделия="Эскиз платка", Артикул="---",
                                   Год_Создания="---",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-hriz.jpg)", Размер="---"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Кайма", Вид_Изделия="Эскиз платка", Артикул="№ 277",
                                   Год_Создания="1958",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-kayma-277.jpg)", Размер="79.5на84.5"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Русь", Вид_Изделия="Эскиз платка", Артикул="---",
                                   Год_Создания="---",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-plat-rus.jpg)", Размер="---"),
######################################################################
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Без названия 26", Вид_Изделия="Эскиз покрывала", Артикул="---",
                                   Год_Создания="1947",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-pokr-1947.png)", Размер="74.5на86.0"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Без названия 27", Вид_Изделия="Эскиз скатерти", Артикул="---",
                                   Год_Создания="1946",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-skat-1946.png)", Размер="75на90"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Без названия 28", Вид_Изделия="Эскиз для ткани", Артикул="---",
                                   Год_Создания="1967",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-ris-tkani-3.jpg)", Размер="32.5на33"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Без названия 29", Вид_Изделия="Эскиз для ткани", Артикул="№ 1613",
                                   Год_Создания="---",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-ris-tkani-1.jpg)", Размер="---"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Без названия 30", Вид_Изделия="Эскиз для ткани", Артикул="№ 1612",
                                   Год_Создания="---",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-ris-tkani-2.jpg)", Размер="---"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Японский стиль", Вид_Изделия="Эскиз покрывала", Артикул="----",
                                   Год_Создания="1948",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-pokr-japonstil.png)", Размер="79на92"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Украинский стиль", Вид_Изделия="Эскиз покрывала", Артикул="---",
                                   Год_Создания="1949",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-zvezd-2032](static/esk-pokryv-Ukrainastyle.png)", Размер="75на87"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Восточный",Вид_Изделия="Эскиз платка",Артикул="№ 156",Год_Создания="1940",
                                   Материал="Бумага",Техника="Гуашь",Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-rusuzor](static/vostoch-156.jpg)",Размер="50на50"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Без названия 31", Вид_Изделия="Эскиз платка", Артикул="№ 196",
                                   Год_Создания="1954",
                                   Материал="Бумага", Техника="Гуашь", Примечание="Компьютерная симуляция платка",
                                   Фотография="![esk-plat-rusuzor](static/esk-plat-196.jpg)", Размер="53.5на54"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Без названия 32", Вид_Изделия="Эскиз скатерти", Артикул="---",
                     Год_Создания="---",
                     Материал="---", Техника="---", Примечание="---",
                     Фотография="![esk-plat-rusuzor](static/esk-plat-skatert-1940.jpg)", Размер="---"),
PlatochnaBazaNew(Автор="Семён Рыжов",Название="Без названия 33", Вид_Изделия="Эскиз занавески", Артикул="---",
                     Год_Создания="---",
                     Материал="---", Техника="---", Примечание="---",
                     Фотография="![esk-plat-rusuzor](static/esk-zanav.jpg)", Размер="---")
]
data_platoky=[
PlatochnaBaza(Название_Платка="Вологда", Фотография_1="![platokvologda](static/vologda.jpg)"),
PlatochnaBaza(Название_Платка="Кармен-Сюита", Фотография_1="![platokkarmensuita](static/karmen-suita.jpg)"),
PlatochnaBaza(Название_Платка="Золотые россыпи", Фотография_1="![platokzolotyjerossypy](static/zolotyje-rossypy.jpg)"),
PlatochnaBaza(Название_Платка="Бесприданница",Фотография_1="![platokbezpridannica](static/bezpridannica.jpg)"),
PlatochnaBaza(Название_Платка="Мурсия",Фотография_1="![platokmursia](static/mursia.jpg)"),
PlatochnaBaza(Название_Платка="Аленький Цветочек",Фотография_1="![platokalenki-cvetochek](static/alenki-cvetochek.jpg)"),
PlatochnaBaza(Название_Платка="Парадокс",Фотография_1="![platokparadoks](static/paradoks.jpg)"),
PlatochnaBaza(Название_Платка="Вдохновение",Фотография_1="![platokvdohnovenijes](static/vdohnovenije.jpg)"),
PlatochnaBaza(Название_Платка="Дездемона",Фотография_1="![platokdezdemona](static/dezdemona.jpg)"),
PlatochnaBaza(Название_Платка="А мы из Павловского Посада",Фотография_1="![platokdezdemona](static/myizpavlovpos.jpg)"),
PlatochnaBaza(Название_Платка="Возьмёмся за руки, друзья",Фотография_1="![platokdezdemona](static/vozzarukdruz.jpg)"),
PlatochnaBaza(Название_Платка="Возьмёмся за руки, друзья - вариант 2",Фотография_1="![platokdezdemona](static/vozmzaruki-2.jpg)"),
PlatochnaBaza(Название_Платка="Возьмёмся за руки, друзья - вариант 3",Фотография_1="![platokdezdemona](static/vozmzaruki-3.jpg)"),
PlatochnaBaza(Название_Платка="Возьмёмся за руки, друзья - вариант 4",Фотография_1="![platokdezdemona](static/vozmzaruki-4.jpg)"),
PlatochnaBaza(Название_Платка="Возьмёмся за руки, друзья - вариант 5",Фотография_1="![platokdezdemona](static/vozmzaruki-5.jpg)"),
PlatochnaBaza(Название_Платка="Возьмёмся за руки, друзья - вариант 6",Фотография_1="![platokdezdemona](static/vozmzaruki-6.jpg)"),
PlatochnaBaza(Название_Платка="Старый романс",Фотография_1="![platokdezdemona](static/staryromans.jpg)"),
PlatochnaBaza(Название_Платка="Повесть пламенных лет (1917-1967)",Фотография_1="![platokdezdemona](static/povestplamlet.jpg)"),
PlatochnaBaza(Название_Платка="Повесть пламенных лет (1917-1967)",Фотография_1="![platokdezdemona](static/povestplamlet2.jpg)"),
PlatochnaBaza(Название_Платка="Повесть пламенных лет (1917-1967)",Фотография_1="![platokdezdemona](static/povestplamlet3.jpg)"),
PlatochnaBaza(Название_Платка="Русская красавица - вариант 1",Фотография_1="![platokdezdemona](static/ruskrasavica.jpg)"),
PlatochnaBaza(Название_Платка="Русская красавица - вариант 2",Фотография_1="![platokdezdemona](static/russkras2.jpg)"),
PlatochnaBaza(Название_Платка="Русская красавица - вариант 3",Фотография_1="![platokdezdemona](static/russkras3.jpg)"),
PlatochnaBaza(Название_Платка="Павловские зори",Фотография_1="![platokpavlovzori](static/pavlovzori.jpg)"),
PlatochnaBaza(Название_Платка="Лет до ста расти нам без старости",Фотография_1="![platokpavlovzori](static/letdo100rasti.jpg)"),
PlatochnaBaza(Название_Платка="Коллаж/Вернисаж",Фотография_1="![platokpavlovzori](static/vernisaz.jpg)"),
PlatochnaBaza(Название_Платка="Коллаж/Вернисаж - вариант 2",Фотография_1="![platokpavlovzori](static/vernisaz-2.jpg)"),
PlatochnaBaza(Название_Платка="Коллаж/Вернисаж - вариант 3",Фотография_1="![platokpavlovzori](static/vernisaz-3.jpg)"),
PlatochnaBaza(Название_Платка="Коллаж/Вернисаж - вариант 4",Фотография_1="![platokpavlovzori](static/vernisaz-4.jpg)"),
PlatochnaBaza(Название_Платка="Алёнушка",Фотография_1="![platokpavlovzori](static/alenushka.jpg)"),
PlatochnaBaza(Название_Платка="Бал у Лариных",Фотография_1="![platokpavlovzori](static/ballarin.jpg)"),
PlatochnaBaza(Название_Платка="Ах, ты, душенька, красна девица",Фотография_1="![platokpavlovzori](static/ahtydushen.jpg)"),
PlatochnaBaza(Название_Платка="Приз",Фотография_1="![platokpavlovzori](static/priz.jpg)"),
PlatochnaBaza(Название_Платка="Зрелый возраст",Фотография_1="![platokpavlovzori](static/zrelvozr.jpg)"),
PlatochnaBaza(Название_Платка="Зрелый возраст - вариант 2",Фотография_1="![platokpavlovzori](static/zrelvozr-2.jpg)"),
PlatochnaBaza(Название_Платка="Зрелый возраст - вариант 3",Фотография_1="![platokpavlovzori](static/zrelvozr-3.jpg)"),
PlatochnaBaza(Название_Платка="Зрелый возраст - вариант 4",Фотография_1="![platokpavlovzori](static/zrelvozr-4.jpg)"),
PlatochnaBaza(Название_Платка="Зрелый возраст - вариант 5",Фотография_1="![platokpavlovzori](static/zrelvozr-5.jpg)"),
PlatochnaBaza(Название_Платка="Зрелый возраст - вариант 6",Фотография_1="![platokpavlovzori](static/zrelvozr-6.jpg)"),
PlatochnaBaza(Название_Платка="Зрелый возраст - вариант 7",Фотография_1="![platokpavlovzori](static/zrelvozr-7.jpg)"),
PlatochnaBaza(Название_Платка="Жемчужное ожерелье",Фотография_1="![platokpavlovzori](static/zemozher.jpg)"),
PlatochnaBaza(Название_Платка="Кармен",Фотография_1="![platokpavlovzori](static/karmen.jpg)"),
PlatochnaBaza(Название_Платка="Медальон",Фотография_1="![platokpavlovzori](static/medaljon.jpg)"),
PlatochnaBaza(Название_Платка="Северная Пальмира",Фотография_1="![platokpavlovzori](static/severpalm.jpg)"),
PlatochnaBaza(Название_Платка="Именины",Фотография_1="![platokpavlovzori](static/imeniny.jpg)"),
PlatochnaBaza(Название_Платка="Сиреневый туман",Фотография_1="![platokpavlovzori](static/sirenevtum.jpg)"),
PlatochnaBaza(Название_Платка="Оружейная палата",Фотография_1="![platokpavlovzori](static/oruzpalat.jpg)"),
PlatochnaBaza(Название_Платка="Ретро",Фотография_1="![platokpavlovzori](static/retro.jpg)"),
PlatochnaBaza(Название_Платка="Цветущее поле",Фотография_1="![platokpavlovzori](static/cvetpole.jpg)"),
PlatochnaBaza(Название_Платка="Красный",Фотография_1="![platokpavlovzori](static/krasny.jpg)"),
PlatochnaBaza(Название_Платка="Раздумья",Фотография_1="![platokpavlovzori](static/razdumja.jpg)"),
PlatochnaBaza(Название_Платка="Последний парад",Фотография_1="![platokpavlovzori](static/posledniparad.jpg)"),
PlatochnaBaza(Название_Платка="Покой",Фотография_1="![platokpavlovzori](static/pokoi.jpg)"),
PlatochnaBaza(Название_Платка="Подмосковная краса",Фотография_1="![platokpavlovzori](static/podmoskvkrasa.jpg)"),
PlatochnaBaza(Название_Платка="Сударушка",Фотография_1="![platokpavlovzori](static/sudarushka.jpg)"),
PlatochnaBaza(Название_Платка="Царская невеста",Фотография_1="![platokpavlovzori](static/carskajanevesta.jpg)"),
PlatochnaBaza(Название_Платка="Златые горы",Фотография_1="![platokpavlovzori](static/zlatygory.jpg)"),
PlatochnaBaza(Название_Платка="Красное кружево",Фотография_1="![platokpavlovzori](static/krasnojekruzevo.jpg)"),
PlatochnaBaza(Название_Платка="Малахит",Фотография_1="![platokpavlovzori](static/malahit.jpg)"),
PlatochnaBaza(Название_Платка="Фаберже",Фотография_1="![platokpavlovzori](static/faberze.jpg)"),
PlatochnaBaza(Название_Платка="Василиса Прекрасная",Фотография_1="![platokpavlovzori](static/vasilisaprekr.jpg)"),
PlatochnaBaza(Название_Платка="Каменный цветок",Фотография_1="![platokpavlovzori](static/kamenycvet.jpg)"),
PlatochnaBaza(Название_Платка="Ковёр-самолёт",Фотография_1="![platokpavlovzori](static/kaversamol.jpg)"),
PlatochnaBaza(Название_Платка="Кащеево царство",Фотография_1="![platokpavlovzori](static/kashevocarstv.jpg)"),
PlatochnaBaza(Название_Платка="Снегурочка",Фотография_1="![platokpavlovzori](static/snegurochka.jpg)"),
PlatochnaBaza(Название_Платка="Финист - ясный сокол",Фотография_1="![platokpavlovzori](static/finist.jpg)"),
PlatochnaBaza(Название_Платка="Фольклор",Фотография_1="![platokpavlovzori](static/folklor.jpg)"),
PlatochnaBaza(Название_Платка="Кадриль",Фотография_1="![platokpavlovzori](static/kadril.jpg)"),
PlatochnaBaza(Название_Платка="Золотой улей",Фотография_1="![platokpavlovzori](static/zolotoyuley.jpg)"),
PlatochnaBaza(Название_Платка="Емеля",Фотография_1="![platokpavlovzori](static/emelja.jpg)"),
PlatochnaBaza(Название_Платка="Царевна-лягушка",Фотография_1="![platokpavlovzori](static/carevnaljagush.jpg)"),
PlatochnaBaza(Название_Платка="Розовая диадема",Фотография_1="![platokpavlovzori](static/diadema.jpg)"),
PlatochnaBaza(Название_Платка="Серебряная музыка",Фотография_1="![platokpavlovzori](static/muzyka.jpg)"),
PlatochnaBaza(Название_Платка="Бирюзовое колечко",Фотография_1="![platokpavlovzori](static/kolecko.jpg)"),
PlatochnaBaza(Название_Платка="Злато-серебро",Фотография_1="![platokpavlovzori](static/zlatosrebro.jpg)"),
PlatochnaBaza(Название_Платка="Балаганчик",Фотография_1="![platokpavlovzori](static/balagan.jpg)"),
PlatochnaBaza(Название_Платка="Карусель",Фотография_1="![platokpavlovzori](static/karusel.jpg)"),
PlatochnaBaza(Название_Платка="Мир дому твоему",Фотография_1="![platokpavlovzori](static/mirdomu.jpg)"),
PlatochnaBaza(Название_Платка="В сто сорок солнц закат пылал",Фотография_1="![platokpavlovzori](static/v140solnczakat.jpg)"),
PlatochnaBaza(Название_Платка="В сто сорок солнц закат пылал - вариант 2",Фотография_1="![platokpavlovzori](static/v140solnczakat-1.jpg)"),
PlatochnaBaza(Название_Платка="В сто сорок солнц закат пылал - вариант 3",Фотография_1="![platokpavlovzori](static/v140solnczakat-2.jpg)"),
PlatochnaBaza(Название_Платка="В сто сорок солнц закат пылал - вариант 4",Фотография_1="![platokpavlovzori](static/v140solnczakat-3.jpg)"),
PlatochnaBaza(Название_Платка="В сто сорок солнц закат пылал - вариант 5",Фотография_1="![platokpavlovzori](static/v140solnczakat-4.jpg)"),
PlatochnaBaza(Название_Платка="В сто сорок солнц закат пылал - вариант 6",Фотография_1="![platokpavlovzori](static/v140solnczakat-5.jpg)"),
PlatochnaBaza(Название_Платка="Полдень",Фотография_1="![platokpavlovzori](static/polden.jpg)"),
PlatochnaBaza(Название_Платка="Сказки ночи",Фотография_1="![platokpavlovzori](static/skazkinochi.jpg)"),
PlatochnaBaza(Название_Платка="Москва - 850",Фотография_1="![platokpavlovzori](static/moskva850.jpg)"),
PlatochnaBaza(Название_Платка="Осанна",Фотография_1="![platokpavlovzori](static/osanna.jpg)"),
PlatochnaBaza(Название_Платка="Деревенский гостинец",Фотография_1="![platokpavlovzori](static/derevengostinec.jpg)"),
PlatochnaBaza(Название_Платка="Розовый перекат/Иваново - город первого Совета",Фотография_1="![platokpavlovzori](static/rozovyperekat.jpg)"),
PlatochnaBaza(Название_Платка="Оазис",Фотография_1="![platokpavlovzori](static/oazis.jpg)"),
PlatochnaBaza(Название_Платка="Покрывало Узбекское",Фотография_1="![platokpavlovzori](static/uzbeksky.JPG)"),
PlatochnaBaza(Название_Платка="ППФ-84",Фотография_1="![platokpavlovzori](static/ppf94.jpg)"),
PlatochnaBaza(Название_Платка="Люкс/Розы и гирлянда",Фотография_1="![platokpavlovzori](static/luks.jpg)"),
PlatochnaBaza(Название_Платка="Эстония",Фотография_1="![platokpavlovzori](static/estonija.jpg)"),
PlatochnaBaza(Название_Платка="Латвия",Фотография_1="![platokpavlovzori](static/latvija.jpg)"),
PlatochnaBaza(Название_Платка="Киргизская",Фотография_1="![platokpavlovzori](static/kirgizija.jpg)"),
PlatochnaBaza(Название_Платка="Киргизская, вариант 2",Фотография_1="![platokpavlovzori](static/kirgizija2.jpg)"),
PlatochnaBaza(Название_Платка="Хохлома",Фотография_1="![platokpavlovzori](static/hohloma.jpg)"),
PlatochnaBaza(Название_Платка="Ярославия",Фотография_1="![platokpavlovzori](static/jaroslavija.jpg)"),
PlatochnaBaza(Название_Платка="Ярославия - вариант 2",Фотография_1="![platokpavlovzori](static/jaroslavija2.jpg)"),
PlatochnaBaza(Название_Платка="Ярославия - вариант 3",Фотография_1="![platokpavlovzori](static/jaroslavija3.jpg)"),
PlatochnaBaza(Название_Платка="ППД-54/Людмила Зыкина",Фотография_1="![platokpavlovzori](static/ppd-54.jpg)"),
PlatochnaBaza(Название_Платка="ППД-54/Людмила Зыкина - вариант 2",Фотография_1="![platokpavlovzori](static/ppd-54-2.jpg)"),
PlatochnaBaza(Название_Платка="ППД-54/Людмила Зыкина - вариант 3",Фотография_1="![platokpavlovzori](static/ppd-54-3.jpg)"),
PlatochnaBaza(Название_Платка="ППД-210",Фотография_1="![platokpavlovzori](static/ППД-210.jpg)"),
PlatochnaBaza(Название_Платка="Шмидтовский/Шаль матушки Бальзаминова - вариант 1",Фотография_1="![platokpavlovzori](static/smidt1.jpg)"),
PlatochnaBaza(Название_Платка="Шмидтовский/Шаль матушки Бальзаминова - вариант 2",Фотография_1="![platokpavlovzori](static/smidt2.JPG)"),
PlatochnaBaza(Название_Платка="Шмидтовский/Шаль матушки Бальзаминова - вариант 3",Фотография_1="![platokpavlovzori](static/smidt3.jpg)"),
PlatochnaBaza(Название_Платка="ППД-53",Фотография_1="![platokpavlovzori](static/ППД_53.jpg)"),
PlatochnaBaza(Название_Платка="ППД-52",Фотография_1="![platokpavlovzori](static/ППД_52.jpg)"),
PlatochnaBaza(Название_Платка="ППБ-80/Разбитые сердечки",Фотография_1="![platokpavlovzori](static/ППБ_80.jpg)"),
PlatochnaBaza(Название_Платка="ППГ-29",Фотография_1="![platokpavlovzori](static/ППГ_29.jpg)"),
PlatochnaBaza(Название_Платка="ППГ-30",Фотография_1="![platokpavlovzori](static/ППГ_30.jpg)"),
PlatochnaBaza(Название_Платка="ППФ-46/Три розы",Фотография_1="![platokpavlovzori](static/ппф_46.jpg)"),
PlatochnaBaza(Название_Платка="ППФ-47",Фотография_1="![platokpavlovzori](static/ппф_47.JPG)"),
PlatochnaBaza(Название_Платка="ППУ-23",Фотография_1="![platokpavlovzori](static/ппу_23.JPG)"),
PlatochnaBaza(Название_Платка="ППФ-11",Фотография_1="![platokpavlovzori](static/ппф_11.JPG)"),
PlatochnaBaza(Название_Платка="ППФ-69",Фотография_1="![platokpavlovzori](static/ппф_69.jpg)"),
PlatochnaBaza(Название_Платка="ППГ-36",Фотография_1="![platokpavlovzori](static/ППГ-36.jpg)"),
PlatochnaBaza(Название_Платка="ППГ-45",Фотография_1="![platokpavlovzori](static/ППГ_45.jpg)"),
PlatochnaBaza(Название_Платка="ППГ-45 - Вариант2",Фотография_1="![platokpavlovzori](static/ППГ_45_2.jpg)"),
PlatochnaBaza(Название_Платка="ППГ-43",Фотография_1="![platokpavlovzori](static/ППГ43.JPG)"),
PlatochnaBaza(Название_Платка="ППГ-34/ППХ-80",Фотография_1="![platokpavlovzori](static/ППГ34.jpg)"),
PlatochnaBaza(Название_Платка="ППX-80/ППГ-34",Фотография_1="![platokpavlovzori](static/ППХ_80.jpg)"),
PlatochnaBaza(Название_Платка="ППГ-39/Ярмарка",Фотография_1="![platokpavlovzori](static/jarmarka.jpg)"),
PlatochnaBaza(Название_Платка="ППФ-164",Фотография_1="![platokpavlovzori](static/ппф_164.jpg)"),
PlatochnaBaza(Название_Платка="ППГ-59/Невеста",Фотография_1="![platokpavlovzori](static/nevesta.jpg)"),
PlatochnaBaza(Название_Платка="ППГ-49",Фотография_1="![platokpavlovzori](static/ППГ_49.jpg)"),
PlatochnaBaza(Название_Платка="ППX-117",Фотография_1="![platokpavlovzori](static/pph-117.jpg)"),
PlatochnaBaza(Название_Платка="ППГ-52/ППХ-105",Фотография_1="![platokpavlovzori](static/ППГ_52.jpg)"),
PlatochnaBaza(Название_Платка="ППХ-105/ППГ_52",Фотография_1="![platokpavlovzori](static/ппх105.jpg)"),
PlatochnaBaza(Название_Платка="ППД-50/Подарок маме",Фотография_1="![platokpavlovzori](static/podarokmame.jpg)"),
PlatochnaBaza(Название_Платка="ППГ-25",Фотография_1="![platokpavlovzori](static/ППГ_25.JPG)"),
PlatochnaBaza(Название_Платка="ППГ-25 - вариант 2",Фотография_1="![platokpavlovzori](static/ППГ_25_2.jpg)"),
PlatochnaBaza(Название_Платка="ППГ-75",Фотография_1="![platokpavlovzori](static/ППГ_75.jpg)"),
PlatochnaBaza(Название_Платка="ППГ-75 - вариант 2",Фотография_1="![platokpavlovzori](static/ППГ_75_2.jpg)"),
PlatochnaBaza(Название_Платка="ППД-49",Фотография_1="![platokpavlovzori](static/ППД_49.jpg)"),
PlatochnaBaza(Название_Платка="ППД-49 - вариант 2",Фотография_1="![platokpavlovzori](static/ППД_49_2.jpg)"),
PlatochnaBaza(Название_Платка="ППД-51",Фотография_1="![platokpavlovzori](static/ППД_51.jpg)"),
PlatochnaBaza(Название_Платка="ППД-51 - вариант 2",Фотография_1="![platokpavlovzori](static/ППД_51_2.jpg)"),
PlatochnaBaza(Название_Платка="Восьмое марта - вариант 1",Фотография_1="![platokpavlovzori](static/8marta1.jpg)"),
PlatochnaBaza(Название_Платка="Восьмое марта - вариант 2",Фотография_1="![platokpavlovzori](static/8marta2.jpg)"),
PlatochnaBaza(Название_Платка="Восьмое марта - вариант 3",Фотография_1="![platokpavlovzori](static/8marta3.jpg)"),
PlatochnaBaza(Название_Платка="ППГ-37",Фотография_1="![platokpavlovzori](static/ППГ_37.jpg)"),
PlatochnaBaza(Название_Платка="ППБ-79",Фотография_1="![platokpavlovzori](static/ППБ-79-1.jpg)"),
PlatochnaBaza(Название_Платка="ППБ-79 - вариант 2 ",Фотография_1="![platokpavlovzori](static/ППБ-79-2.jpg)"),
PlatochnaBaza(Название_Платка="ППБ-79 - вариант 3",Фотография_1="![platokpavlovzori](static/ППБ-79-3.jpg)"),
PlatochnaBaza(Название_Платка="ППБ-79 - вариант 4",Фотография_1="![platokpavlovzori](static/ППБ-79-4.jpg)"),
PlatochnaBaza(Название_Платка="ППБ-79 - вариант 5",Фотография_1="![platokpavlovzori](static/ППБ-79-5.jpg)"),
PlatochnaBaza(Название_Платка="ППБ-27",Фотография_1="![platokpavlovzori](static/ППБ-27-1.jpg)"),
PlatochnaBaza(Название_Платка="ППБ-27 - вариант 2",Фотография_1="![platokpavlovzori](static/ППБ-27-2.jpg)"),
PlatochnaBaza(Название_Платка="ППБ-27 - вариант 3",Фотография_1="![platokpavlovzori](static/ППБ-27-3.jpg)"),
PlatochnaBaza(Название_Платка="ППX-36",Фотография_1="![platokpavlovzori](static/pph-36.jpg)"),
PlatochnaBaza(Название_Платка="ППУ-34 - вариант 1",Фотография_1="![platokpavlovzori](static/ппу-34-1.jpg)"),
PlatochnaBaza(Название_Платка="ППУ-34 - вариант 2",Фотография_1="![platokpavlovzori](static/ппу-34-2.jpg)"),
PlatochnaBaza(Название_Платка="ППУ-34 - вариант 3",Фотография_1="![platokpavlovzori](static/ппу-34-3.jpg)"),
PlatochnaBaza(Название_Платка="ППУ-34 - вариант 4",Фотография_1="![platokpavlovzori](static/ппу-34-4.jpg)"),
PlatochnaBaza(Название_Платка="ППУ-34 - вариант 5",Фотография_1="![platokpavlovzori](static/ппу-34-5.jpg)"),
PlatochnaBaza(Название_Платка="Боярышня, вариант 1",Фотография_1="![platokpavlovzori](static/borjarysh-1.jpg)"),
PlatochnaBaza(Название_Платка="Боярышня, вариант 2",Фотография_1="![platokpavlovzori](static/borjarysh-2.jpg)"),
PlatochnaBaza(Название_Платка="Боярышня, вариант 3",Фотография_1="![platokpavlovzori](static/borjarysh-3.jpg)"),
PlatochnaBaza(Название_Платка="ППД-56 - вариант 1",Фотография_1="![platokpavlovzori](static/ppd-56-1.JPG)"),
PlatochnaBaza(Название_Платка="ППД-56 - вариант 2",Фотография_1="![platokpavlovzori](static/ppd-56-2.jpg)"),
PlatochnaBaza(Название_Платка="ППД-56 - вариант 3",Фотография_1="![platokpavlovzori](static/ppd-56-3.jpg)"),
PlatochnaBaza(Название_Платка="ППД-56 - вариант 4",Фотография_1="![platokpavlovzori](static/ppd-56-4.jpg)"),
PlatochnaBaza(Название_Платка="ППД-56 - вариант 5",Фотография_1="![platokpavlovzori](static/ppd-56-5.JPG)"),
PlatochnaBaza(Название_Платка="Олимпиада 80",Фотография_1="![platokpavlovzori](static/olympiada80.jpg)"),
PlatochnaBaza(Название_Платка="Загорские колокола",Фотография_1="![platokpavlovzori](static/zagorkolokol-1.jpg)"),
PlatochnaBaza(Название_Платка="Загорские колокола - вариант 2",Фотография_1="![platokpavlovzori](static/zagorkolokol-2.jpg)"),
PlatochnaBaza(Название_Платка="Загорские колокола - вариант 3",Фотография_1="![platokpavlovzori](static/zagorkolokol-3.jpg)"),
PlatochnaBaza(Название_Платка="Загорские колокола - вариант 4",Фотография_1="![platokpavlovzori](static/zagorkolokol-4.JPG)"),
PlatochnaBaza(Название_Платка="Загорские колокола - вариант 5",Фотография_1="![platokpavlovzori](static/zagorkolok-5.jpg)"),
PlatochnaBaza(Название_Платка="Барышня",Фотография_1="![platokpavlovzori](static/barysh.jpg)"),
PlatochnaBaza(Название_Платка="Город мастеров/ 150 лет городу",Фотография_1="![platokpavlovzori](static/gorodmaster.jpg)"),
PlatochnaBaza(Название_Платка="Времена года - весна - оригинал 1974",Фотография_1="![platokpavlovzori](static/vrgdvesna1974.jpg)"),
PlatochnaBaza(Название_Платка="Времена года - лето - оригинал 1980",Фотография_1="![platokpavlovzori](static/vrgdleto1980.jpg)"),
PlatochnaBaza(Название_Платка="Времена года - осень - оригинал 1980",Фотография_1="![platokpavlovzori](static/vrgdosen1980.jpg)"),
PlatochnaBaza(Название_Платка="Времена года - зима - оригинал 1980",Фотография_1="![platokpavlovzori](static/vrgdzima1980.jpg)"),
PlatochnaBaza(Название_Платка="Времена года - весна - выпуск 2021 - вариант - 1",Фотография_1="![platokpavlovzori](static/vrgdvesna22-1.jpg)"),
PlatochnaBaza(Название_Платка="Времена года - весна - выпуск 2021 - вариант - 2",Фотография_1="![platokpavlovzori](static/vrgdvesna22-2.jpg)"),
PlatochnaBaza(Название_Платка="Времена года - весна - выпуск 2021 - вариант - 3",Фотография_1="![platokpavlovzori](static/vrgdvesna22-3.jpg)"),
PlatochnaBaza(Название_Платка="Времена года - лето - выпуск 2021 - вариант - 1",Фотография_1="![platokpavlovzori](static/vrgdleto22-11.jpg)"),
PlatochnaBaza(Название_Платка="Времена года - лето - выпуск 2021 - вариант - 2",Фотография_1="![platokpavlovzori](static/vrgdleto22-22.jpg)"),
PlatochnaBaza(Название_Платка="Времена года - лето - выпуск 2021 - вариант - 3",Фотография_1="![platokpavlovzori](static/vrgdleto22-33.jpg)"),
PlatochnaBaza(Название_Платка="Времена года - осень - выпуск 2021 - вариант - 1",Фотография_1="![platokpavlovzori](static/vrgdosen22-1.jpg)"),
PlatochnaBaza(Название_Платка="Времена года - осень - выпуск 2021 - вариант - 2",Фотография_1="![platokpavlovzori](static/vrgdosen22-2.jpg)"),
PlatochnaBaza(Название_Платка="Времена года - осень - выпуск 2021 - вариант - 3",Фотография_1="![platokpavlovzori](static/vrgdosen22-3.jpg)"),
PlatochnaBaza(Название_Платка="Времена года - зима - выпуск 2021 - вариант - 1",Фотография_1="![platokpavlovzori](static/vrgdzima22-1.jpg)"),
PlatochnaBaza(Название_Платка="Времена года - зима - выпуск 2021 - вариант - 2",Фотография_1="![platokpavlovzori](static/vrgdzima22-2.jpg)"),
PlatochnaBaza(Название_Платка="Времена года - зима - выпуск 2021 - вариант - 3",Фотография_1="![platokpavlovzori](static/vrgdzima22-3.jpg)"),
PlatochnaBaza(Название_Платка="Петрушка",Фотография_1="![platokpavlovzori](static/petruska.jpg)"),
PlatochnaBaza(Название_Платка="Времена года - весна - выпуск 1990",Фотография_1="![platokpavlovzori](static/vrgdvesna1990.jpg)"),
PlatochnaBaza(Название_Платка="Времена года - лето - выпуск 1990",Фотография_1="![platokpavlovzori](static/vrgdleto1990.jpg)"),
PlatochnaBaza(Название_Платка="Времена года - осень - выпуск 1990 - вариант 1",Фотография_1="![platokpavlovzori](static/vrgdosen1990-1.jpg)"),
PlatochnaBaza(Название_Платка="Времена года - осень - выпуск 1990 - вариант 2",Фотография_1="![platokpavlovzori](static/vrgdosen1990-2.JPG)"),
PlatochnaBaza(Название_Платка="Времена года - зима - выпуск 1990 - вариант 1",Фотография_1="![platokpavlovzori](static/vrgdzima1990-1.jpg)"),
PlatochnaBaza(Название_Платка="Времена года - зима - выпуск 1990 - вариант 2",Фотография_1="![platokpavlovzori](static/vrgdzima1990-2.JPG)"),
PlatochnaBaza(Название_Платка="Времена года - доп. выпуск 1990 - вариант 1",Фотография_1="![platokpavlovzori](static/vrgd1990dop-1.JPG)"),
PlatochnaBaza(Название_Платка="Времена года - доп. выпуск 1990 - вариант 2",Фотография_1="![platokpavlovzori](static/vrgd1990dop-2.jpg)"),
PlatochnaBaza(Название_Платка="Времена года - доп. выпуск 1990 - вариант 3",Фотография_1="![platokpavlovzori](static/vrgd1990dop-3.jpg)"),
PlatochnaBaza(Название_Платка="Времена года - доп. выпуск 1990 - вариант 4",Фотография_1="![platokpavlovzori](static/vrgd1990dop-4.jpg)"),
PlatochnaBaza(Название_Платка="Времена года - доп. выпуск 1990 - вариант 5",Фотография_1="![platokpavlovzori](static/vrgd1990dop-5.JPG)"),
PlatochnaBaza(Название_Платка="Времена года - доп. выпуск 1990 - вариант 6",Фотография_1="![platokpavlovzori](static/vrgd1990dop-6.JPG)"),
PlatochnaBaza(Название_Платка="Времена года - доп. выпуск 1990 - вариант 7",Фотография_1="![platokpavlovzori](static/vrgd1990dop-7.jpg)"),
PlatochnaBaza(Название_Платка="Покрывало № 7",Фотография_1="![platokpavlovzori](static/pokryvalo7.jpg)"),
PlatochnaBaza(Название_Платка="Времена года - выпуск 1983",Фотография_1="![platokpavlovzori](static/vrgd1983.jpg)"),
PlatochnaBaza(Название_Платка="Времена года - выпуск 1980",Фотография_1="![platokpavlovzori](static/vrgd1980.jpg)"),
]
@gamajun.get("/api/baza",response_model=FastUI,response_model_exclude_none=True)
async def otris_kolority():
    return components.Page(components=
                            [components.Heading(text="Таблица данных по платкам",level=1),
                            components.Table(data=data_platoky,columns=[DisplayLookup(field="Название_Платка",title="Название_Платка",mode=DisplayMode.markdown),
                                                                        DisplayLookup(field="Фотография_1",title="Фотография_1",mode=DisplayMode.markdown),
                                                                         ],),], class_name=" align-items-center fs-1 text-center")
#d-flex flex-column
@gamajun.get("/api/baza2",response_model=FastUI,response_model_exclude_none=True)
async def otris_kolority():
    return components.Page(components=
                            [components.Heading(text="ТАБЛИЦА УЗОРОВ КИСТИ СЕМЁНА РЫЖОВА",level=1),
                            components.Table(data=data_platoky_new,columns=[DisplayLookup(field="Автор",title="Автор",mode=DisplayMode.markdown),
                                DisplayLookup(field="Название",title="Название",mode=DisplayMode.markdown),
                                                                        DisplayLookup(field="Вид_Изделия",title="Вид изделия",mode=DisplayMode.markdown),
                                                                        DisplayLookup(field="Артикул",title="Артикул",mode=DisplayMode.markdown),
                                                                        DisplayLookup(field="Год_Создания",title="Год создания",mode=DisplayMode.markdown),
                                                                        DisplayLookup(field="Техника",title="Техника",mode=DisplayMode.markdown),
                                                                        DisplayLookup(field="Материал",title="Материал",mode=DisplayMode.markdown),
                                                                        DisplayLookup(field="Размер",title="Размер",mode=DisplayMode.markdown),
                                                                        DisplayLookup(field="Примечание",title="Примечание",mode=DisplayMode.markdown),
                                                                        DisplayLookup(field="Фотография",title="Фотография",mode=DisplayMode.markdown),
                                                                         ],),], class_name=" align-items-center fs-6 text-center")
#class_name="fs-6 text-center"
@gamajun.get("/api/results", response_model=FastUI,response_model_exclude_none=True)
async def show_platoky():
    import psycopg2 as ps
    connection = ps.connect(host=os.getenv("DBHOST"), database=os.getenv("DBNAME"), user=os.getenv("DBUSERNAME"),
    password=os.getenv("DBPASSWORD"), port=os.getenv("DBPORT"))
    cursor = connection.cursor()
    zapros = "SELECT * FROM ПППЛАТКИ ORDER BY id ASC ;"
    cursor.execute(zapros)
    vedomost=[]
    while True:
        next_row = cursor.fetchone()
        if next_row:
            platok_disp=Platok_Schema(id=next_row[0], Название_Платка = next_row[1], Автор_Платка= next_row[2],
            Колорит_1= next_row[3], Колорит_2= next_row[4], Колорит_3 = next_row[5], Колорит_4= next_row[6],
            Колорит_5= next_row[7], Узор_Темени= next_row[8], Узор_Сердцевины= next_row[9], Узор_Сторон= next_row[10],
            Узор_Углов= next_row[11], Узор_Края= next_row[12], Цветы_Орнамент=next_row[13],
            Изображённый_Цветок_1=next_row[14], Изображённый_Цветок_2=next_row[15], Изображённый_Цветок_3=next_row[16],
            Изображённый_Цветок_4=next_row[17], Изображённый_Цветок_5=next_row[18], Размер_Платка=next_row[19],
            Материал_Платка=next_row[20], Материал_Бахромы=next_row[21])
            vedomost.append(platok_disp)
        else:
            cursor.close()
            connection.close()
            return components.Page(components=
                            [components.Heading(text="Вот здесь платоки",level=3),
                             components.Table(data=vedomost),])
class Hudozhniki(BaseModel):
    Имя: str = Field(min_length=2, max_length=32)
    Фамилия: str = Field(min_length=2, max_length=64)
    #Фамилия_Художника_2: str = Field(min_length=2, max_length=32)
    Дата_Рождения: str = Field(min_length=10, max_length=16)
    Возраст_Лет: int
    Дата_Памяти: str = Field(min_length=2, max_length=32)
    Годовщина_Лет: int
    Известные_Узоры: str = Field(min_length=1, max_length=5000)
    Обсуждение_Творчества: str = Field(min_length=1, max_length=1000)
    Фотография_1: str = Field(min_length=3, max_length=100)
    Фотография_2: str = Field(min_length=3, max_length=100)
class Uzory_Kisti_Hudozhnika(BaseModel):
    Название_Узора: str = Field(min_length=4, max_length=840)
    Название_Узора_2: str = Field(min_length=4, max_length=840)
    Название_Узора_3: str = Field(min_length=4, max_length=840)
    Название_Узора_4: str = Field(min_length=4, max_length=840)
    #Фотография_Платка: str = Field(min_length=4, max_length=84)
    #Крупное_фото_платка: str = Field(min_length=4, max_length=84)
class Hudozhiniki_Photo_Telegram(BaseModel):
    Ссылка_Фото_Художника_1: str = Field(min_length=84, max_length=84)
    Ссылка_Фото_Художника_2: str = Field(min_length=84, max_length=84)
class Tradicii_Noshenija(BaseModel):
    Название_Традиции_1: str = Field(min_length=3, max_length=32)
    Название_Традиции_2: str = Field(min_length=3, max_length=32)
    Название_Традиции_3: str = Field(min_length=3, max_length=32)
    Фотография_Традиции_1: str = Field(min_length=3, max_length=32)
    Фотография_Традиции_2: str = Field(min_length=3, max_length=32)
    Фотография_Традиции_3: str = Field(min_length=3, max_length=32)
    Фотография_Традиции_4: str = Field(min_length=3, max_length=32)
    Фотография_Традиции_5: str = Field(min_length=3, max_length=32)
    Историческая_Справка: str = Field(min_length=3, max_length=1000)
    Техника_Завязывания_Одевания: str = Field(min_length=3, max_length=32)
    Видео_1: str = Field(min_length=3, max_length=32)
    Видео_2: str = Field(min_length=3, max_length=32)
    Предназначение_1: str = Field(min_length=3, max_length=32)
    Предназначение_2: str = Field(min_length=3, max_length=32)
    Как_набрасывается_на_голову: str = Field(min_length=3, max_length=32)
    Способ_крепления_платка_1:str = Field(min_length=3, max_length=32)
    Способ_крепления_платка_2:str = Field(min_length=3, max_length=32)
    Принадлежность_исторической_эпохи:str = Field(min_length=3, max_length=32)
    Принадлежность_к_слоям_общества:str = Field(min_length=3, max_length=32)
class TablaTraktKolority(BaseModel):
    Трактовка_Таблица: str = Field(min_length=3, max_length=2000)
class TablaSymboly(BaseModel):
    Название_Символа: str = Field(min_length=3, max_length=32)
    Значение_Символа: str = Field(min_length=5, max_length=1000)
    Ассоциативная_Иллюстрация: str = Field(min_length=3, max_length=85)
    Символ_На_Платке: str = Field(min_length=5, max_length=85)
class TablaColority(BaseModel):
    Cтолбец_Колорита_1: str = Field(min_length=3, max_length=128)
    Cтолбец_Колорита_2: str = Field(min_length=3, max_length=128)
    Cтолбец_Колорита_3: str = Field(min_length=3, max_length=128)
    Cтолбец_Колорита_4: str = Field(min_length=3, max_length=128)
class TablaMnogosloy(BaseModel):
    Cтолбец_Многослойность_1: str = Field(min_length=3, max_length=512)
    Cтолбец_Многослойность_2: str = Field(min_length=3, max_length=512)
    Cтолбец_Многослойность_3: str = Field(min_length=3, max_length=512)
    Cтолбец_Многослойность_4: str = Field(min_length=3, max_length=512)
    Cтолбец_Многослойность_5: str = Field(min_length=3, max_length=512)
    Cтолбец_Многослойность_6: str = Field(min_length=3, max_length=512)
    Cтолбец_Многослойность_7: str = Field(min_length=3, max_length=512)
    Cтолбец_Многослойность_8: str = Field(min_length=3, max_length=512)
import fastui.events as events
smena_narjadov_upr=components.Div(components=
                             [
                                components.Div(components=[
                                     components.Text(text="_"),
                                     components.Text(text="_"),
                                     components.Text(text="_"),
                                     components.Text(text="_"),
                                 ], class_name="fs-5 d-flex flex-column"),
                            components.Div(components=[
                            components.Text(text="_____________________________"),
                            components.Link(components=[components.Text(text="ПОМЕНЯТЬ ПУХОВИК")],on_click=GoToEvent(url="/gamajun/otzyv")),
                            components.Text(text="______________________________"),
                            components.Link(components=[components.Text(text="ПОМЕНЯТЬ ВЕРХНЕЕ ПЛАТЬЕ/САРАФАН")],on_click=GoToEvent(url="/gamajun/otzyv")),
                            components.Text(text="_______________________________"),
                            components.Link(components=[components.Text(text="ПОМЕНЯТЬ КРАСНУЮ РУБАХУ/ВЕРХНЮЮ СОРОЧКУ")],on_click=GoToEvent(url="/gamajun/otzyv")),
                            components.Text(text="_______________________________"),
                            components.Link(components=[components.Text(text="ПОМЕНЯТЬ НИЖНЮЮ СОРОЧКУ")],on_click=GoToEvent(url="/gamajun/otzyv"))
                                                         ],class_name="d-flex flex-column"),
                            components.Div(components=[
                            components.Text(text="_"),
                            components.Text(text="_"),
                            components.Text(text="_"),
                            components.Text(text="_"),
                                 ], class_name="fs-5 d-flex flex-column"),
                            components.Div(components=[
                            components.Text(text="_________________________________"),
                            components.Link(components=[components.Text(text="ПОМЕНЯТЬ ПУХОВИК В НАБОРЕ")],on_click=GoToEvent(url="/gamajun/otzyv")),
                            components.Text(text="__________________________________"),
                            components.Link(components=[components.Text(text="ПОМЕНЯТЬ ВЕРХНЕЕ ПЛАТЬЕ/САРАФАН В НАБОРЕ")],on_click=GoToEvent(url="/gamajun/otzyv")),
                            components.Text(text="__________________________________"),
                            components.Link(components=[components.Text(text="ПОМЕНЯТЬ КРАСНУЮ РУБАХУ/ВЕРХНЮЮ СОРОЧКУ В НАБОРЕ")],on_click=GoToEvent(url="/gamajun/otzyv")),
                            components.Text(text="___________________________________"),
                            components.Link(components=[components.Text(text="ПОМЕНЯТЬ НИЖНЮЮ СОРОЧКУ В НАБОРЕ")],on_click=GoToEvent(url="/gamajun/otzyv"))
                                                        ],class_name="d-flex flex-column"),
                            components.Div(components=[
                            components.Text(text="_"),
                            components.Text(text="_"),
                            components.Text(text="_"),
                            components.Text(text="_")
                                 ], class_name="fs-5 d-flex flex-column"),
                                 components.Div(components=[
                            components.Text(text="_________________________________"),
                            components.Link(components=[components.Text(text="ПОМЕНЯТЬ ПУХОВИК В НАБОРЕ")],on_click=GoToEvent(url="/gamajun/otzyv")),
                            components.Text(text="_________________________________"),
                            components.Link(components=[components.Text(text="ПОМЕНЯТЬ ВЕРХНЕЕ ПЛАТЬЕ/САРАФАН В НАБОРЕ")],on_click=GoToEvent(url="/gamajun/otzyv")),
                            components.Text(text="_________________________________"),
                            components.Link(components=[components.Text(text="ПОМЕНЯТЬ КРАСНУЮ РУБАХУ/ВЕРХНЮЮ СОРОЧКУ В НАБОРЕ")],on_click=GoToEvent(url="/gamajun/otzyv")),
                            components.Text(text="_________________________________"),
                            components.Link(components=[components.Text(text="ПОМЕНЯТЬ НИЖНЮЮ СОРОЧКУ В НАБОРЕ")],on_click=GoToEvent(url="/gamajun/otzyv"))
                                 ], class_name="d-flex flex-column"),
                             ],class_name="d-flex flex-row")
nizn_navigacija=components.Navbar(start_links=[components.Link(
                components=[components.Text(text="ПОДБОРКА МНОГОСЛОЙНЫХ ОБРАЗОВ")],
                on_click=GoToEvent(url="/gamajun/otzyv")),
                components.Link(components=[components.Text(text="О КОНЦЕПЦИИ МНОГОСЛОЙНОСТИ")],
                                on_click=GoToEvent(url="/gamajun/otzyv")),
                components.Link(components=[components.Text(text="НА ГЛАВНУЮ")],
                                on_click=GoToEvent(url="/gamajun/root")),
                components.Link(
                    components=[components.Text(text="ВЫХОД ИЗ ПРИЛОЖЕНИЯ")],
                    on_click=GoToEvent(url="/gamajun/otzyv"))
            ], class_name="d-flex flex-column align-items-start  fs-3")
nizn_panel=components.Navbar(start_links=[components.Link(
                                            components=[components.Text(text="ПОДБОРКА МНОГОСЛОЙНЫХ ОБРАЗОВ")],
                                            on_click=GoToEvent(url="/gamajun/otzyv")),
        components.Link(components=[components.Text(text="О КОНЦЕПЦИИ МНОГОСЛОЙНОСТИ")],
                        on_click=GoToEvent(url="/gamajun/otzyv")),
            components.Link(components=[components.Text(text="НА ГЛАВНУЮ")],
                            on_click=GoToEvent(url="/gamajun/root")),
            components.Link(
                components=[components.Text(text="ВЫХОД ИЗ ПРИЛОЖЕНИЯ")],
                on_click=GoToEvent(url="/gamajun/otzyv")),
components.Link(
                                            components=[components.Text(text="ПОДБОРКА МНОГОСЛОЙНЫХ ОБРАЗОВ")],
                                            on_click=GoToEvent(url="/gamajun/otzyv")),
        components.Link(components=[components.Text(text="О КОНЦЕПЦИИ МНОГОСЛОЙНОСТИ")],
                        on_click=GoToEvent(url="/gamajun/otzyv")),
            components.Link(components=[components.Text(text="НА ГЛАВНУЮ")],
                            on_click=GoToEvent(url="/gamajun/root")),
            components.Link(
                components=[components.Text(text="ВЫХОД ИЗ ПРИЛОЖЕНИЯ")],
                on_click=GoToEvent(url="/gamajun/otzyv")),
components.Link(
                                            components=[components.Text(text="ПОДБОРКА МНОГОСЛОЙНЫХ ОБРАЗОВ")],
                                            on_click=GoToEvent(url="/gamajun/otzyv")),
        components.Link(components=[components.Text(text="О КОНЦЕПЦИИ МНОГОСЛОЙНОСТИ")],
                        on_click=GoToEvent(url="/gamajun/otzyv")),
            components.Link(components=[components.Text(text="НА ГЛАВНУЮ")],
                            on_click=GoToEvent(url="/gamajun/root")),
            components.Link(
                components=[components.Text(text="ВЫХОД ИЗ ПРИЛОЖЕНИЯ")],
                on_click=GoToEvent(url="/gamajun/otzyv")),


        ],class_name="fs-3")
nizn_ssylki=components.Footer(links=[
                            components.Link(components=[components.Text(text="СМЕНИТЬ НИЖНЮЮ СОРОЧКУ")],on_click=GoToEvent(url="/gamajun/otzyv")),
                            components.Link(components=[components.Text(text="СМЕНИТЬ КРАСНУЮ РУБАХУ/ВЕРХНЮЮ СОРОЧКУ")],on_click=GoToEvent(url="/gamajun/otzyv")),
                            components.Link(components=[components.Text(text="СМЕНИТЬ ВЕРХНЕЕ ПЛАТЬЕ/САРАФАН")],on_click=GoToEvent(url="/gamajun/otzyv")),
                            components.Link(components=[components.Text(text="СМЕНИТЬ ПУХОВИК/ВЕРХНЮЮ СОРОЧКУ")],on_click=GoToEvent(url="/gamajun/otzyv")),
                                components.Link(components=[components.Text(text="СМЕНИТЬ НИЖНЮЮ СОРОЧКУ")],
                                                on_click=GoToEvent(url="/gamajun/otzyv")),
                                components.Link(
                                    components=[components.Text(text="СМЕНИТЬ КРАСНУЮ РУБАХУ/ВЕРХНЮЮ СОРОЧКУ")],
                                    on_click=GoToEvent(url="/gamajun/otzyv")),
                                components.Link(components=[components.Text(text="СМЕНИТЬ ВЕРХНЕЕ ПЛАТЬЕ/САРАФАН")],
                                                on_click=GoToEvent(url="/gamajun/otzyv")),
                                components.Link(components=[components.Text(text="СМЕНИТЬ ПУХОВИК/ВЕРХНЮЮ СОРОЧКУ")],
                                                on_click=GoToEvent(url="/gamajun/otzyv")),
                                components.Link(components=[components.Text(text="СМЕНИТЬ НИЖНЮЮ СОРОЧКУ")],
                                                on_click=GoToEvent(url="/gamajun/otzyv")),
                                components.Link(
                                    components=[components.Text(text="СМЕНИТЬ КРАСНУЮ РУБАХУ/ВЕРХНЮЮ СОРОЧКУ")],
                                    on_click=GoToEvent(url="/gamajun/otzyv")),
                                components.Link(components=[components.Text(text="СМЕНИТЬ ВЕРХНЕЕ ПЛАТЬЕ/САРАФАН")],
                                                on_click=GoToEvent(url="/gamajun/otzyv")),
                                components.Link(components=[components.Text(text="СМЕНИТЬ ПУХОВИК/ВЕРХНЮЮ СОРОЧКУ")],
                                                on_click=GoToEvent(url="/gamajun/otzyv")),
                            ],class_name="border-top d-flex flex-row fs-3"),
async def pustyshka():
    return components.Text(text="______________________"),
data_mnogosloy=[
#TablaMnogosloy(Cтолбец_Многослойность_1="Основное предназначение/Аксессуары",Cтолбец_Многослойность_2="Длительное нахождение вне помещения в холодное время года",Cтолбец_Многослойность_3="Пребывание в коллективе мало знакомых людей вне дома, для работы и учёбы",Cтолбец_Многослойность_4="Пребывание в коллективе мало знакомых людей вне дома, для работы и учёбы",Cтолбец_Многослойность_5="Пребывание в коллективе мало знакомых людей вне дома, для работы и учёбы",Cтолбец_Многослойность_6="---",Cтолбец_Многослойность_7="---",Cтолбец_Многослойность_8="---"),
TablaMnogosloy(Cтолбец_Многослойность_1="Зимняя шапка,норка:\n\n!""[сапожки](static/mnogosloy-shapka-B.jpg)\n\nБрошь энтическая:\n\n!""[сапожки](static/mnogosloy-brosh-B.jpg)\n\nПояс:\n\n!""[сапожки](static/многослойность-пояс-зел.jpg)\n\nЗимняя обувь:\n\n!""[сапожки](static/mnogosloy-zelen-sapogi.jpg)",Cтолбец_Многослойность_2="\n\nВерхний платок:\n\n!""[сапожки](static/mnogosloy-platok-zeleny-AAAA.jpg)\n\nНижний платок:\n\n!""[сапожки](static/mnogosloy-platok-zeleny-AAAA.jpg)\n\nШуба/пуховик:\n\n!""[сапожки](static/mnogosloy-puhan-zeleny-e.jpg)",Cтолбец_Многослойность_3="Верхнее платье/сарафан:\n\n!""[сапожки](static/mnogosloy-sarafan-2.jpg)\n\nНижнее платье:\n\n!""[сапожки](static/mnogosloy-platyje-2.jpg)",Cтолбец_Многослойность_4="Венец,ложный кокошник:\n\n!""[сапожки](static/mnogosloy-venec.jpg)\n\nКрепежные магнитики:\n\n!""[сапожки](static/mnogosloy-magnet.jpg)\n\nПоручи:\n\n!""[сапожки](static/mnogosloy-poruch.jpg)\n\nНабор колец:\n\n!""[сапожки](static/mnogosloy-kolca.jpg)\n\nПостолы:\n\n!""[сапожки](static/mnogosloy-zelen-sapogi.jpg)",Cтолбец_Многослойность_5="Верхняя сорочка:\n\n!""[сапожки](static/mnogosloy-sorochka-B2.jpg)\n\nПоясок:\n\n!""[сапожки](static/mnogosloy-pojas-3.jpg)\n\nНижняя сорочка:\n\n!""[сапожки](static//mnogosloy-sorochka-A.jpg)",Cтолбец_Многослойность_6="!""[сапожки](static/mnogosloy-zelen-sapogi.jpg)",Cтолбец_Многослойность_7="Верхний платок ->",Cтолбец_Многослойность_8="!""[сапожки](static/mnogosloy-plat-zelen-A.jpg)"),
]
@gamajun.get("/api/mnogosloy",response_model=FastUI,response_model_exclude_none=True)
async def otris_mnogosloy():
    return [components.PageTitle(text="Конструктор многослойных нарядов"),
        components.Navbar(start_links=[components.Link(
                                            components=[components.Text(text="ПОДБОРКА МНОГОСЛОЙНЫХ ОБРАЗОВ")],
                                            on_click=GoToEvent(url="/gamajun/otzyv")),
        components.Link(components=[components.Text(text="О КОНЦЕПЦИИ МНОГОСЛОЙНОСТИ")],
                        on_click=GoToEvent(url="/gamajun/otzyv")),
            components.Link(components=[components.Text(text="НА ГЛАВНУЮ")],
                            on_click=GoToEvent(url="/gamajun/root")),
            components.Link(
                components=[components.Text(text="ВЫХОД ИЗ ПРИЛОЖЕНИЯ")],
                on_click=GoToEvent(url="/gamajun/otzyv"))
        ],class_name="fs-3 me-3"),
        components.Page(components=[
            components.Div(components=
            [
                components.Heading(text="~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~", level=3),
            components.Heading(text="<--- Конструктор многослойных нарядов --->", level=3),
            components.Heading(text="~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~", level=3)], class_name="d-flex flex-column align-items-center fs-4"),
                            components.Div(components=[components.Table(data=data_mnogosloy,columns=[
                                DisplayLookup(field="Cтолбец_Многослойность_1",title="Аксессуары 1",mode=DisplayMode.markdown),
                                DisplayLookup(field="Cтолбец_Многослойность_2",title="4ой, климатически-защитный:",mode=DisplayMode.markdown),
                                DisplayLookup(field="Cтолбец_Многослойность_3",title="3ий, внешний",mode=DisplayMode.markdown),
                                DisplayLookup(field="Cтолбец_Многослойность_4",title="Аксессуары 2",mode=DisplayMode.markdown),
                                DisplayLookup(field="Cтолбец_Многослойность_5",title="1-ый/2ой,нижний + Исподнее бельё", mode=DisplayMode.markdown)
                                                                    ],),],class_name="align-items-center fs-5"),

                            components.Div(components=
                             [
                                 components.Button(text="Оформить заказ на данный набор многослойной одежды",
                                                   on_click=events.GoToEvent(url="/gamajun/otzyv"),
                                                   class_name="btn btn-success fs-4"),
                                 components.Text(text="_____________________________"),
                                 components.Heading(
                                     text="Если что-то в данном комплекте Вас не устраивает, попробуйте заменить этот элемент одежды:",
                                     level=3),
                                 ], class_name="fs-4 d-flex flex-column align-items-center"),
            #smena_narjadov_upr,
            #nizn_navigacija,
            nizn_panel,
        ],
            class_name="align-items-center fs-5"),
            ]
from templates import nazv_symbolov, opis_symboli, traktovka_kolority, hudozhnik_0, hudozhnik_1, hudozhnik_2, hudozhnik_3
from templates import hudozhnik_4, hudozhnik_5,hudozhnik_6, hudozhnik_7, hudozhnik_8, hudozhnik_9, hudozhnik_10,hudozhnik_11
from templates import hudozhnik_12, hudozhnik_13,hudozhnik_14, hudozhnik_15, hudozhnik_16, hudozhnik_17,hudozhnik_18, hudozhnik_25
from templates import hudozhnik_19, hudozhnik_20,hudozhnik_21, hudozhnik_22,hudozhnik_23,hudozhnik_24, hudozhnik_26, Hudozhniky
from templates import uzor_hudozhnika0,uzor_hudozhnika1,uzor_hudozhnika2,uzor_hudozhnika3,uzor_hudozhnika4,uzor_hudozhnika5
from templates import uzor_hudozhnika6,uzor_hudozhnika7,uzor_hudozhnika8,uzor_hudozhnika9,uzor_hudozhnika10,uzor_hudozhnika11
from templates import uzor_hudozhnika12, uzor_hudozhnika13,uzor_hudozhnika14, uzor_hudozhnika15,  uzor_hudozhnika16
from templates import uzor_hudozhnika17, uzor_hudozhnika18,uzor_hudozhnika19, uzor_hudozhnika20,  uzor_hudozhnika21
from templates import uzor_hudozhnika22, uzor_hudozhnika23,uzor_hudozhnika24, uzor_hudozhnika25,  uzor_hudozhnika26
#,,uzor_hudozhnika10,uzor_hudozhnika11)
#hudozhik_23, hudozhik_24, hudozhik_25
@gamajun.get("/api/mikroblog",response_model=FastUI,response_model_exclude_none=True)
async def otris_mikroblog():
    elementy_bloga = []
    page_title = components.PageTitle(text="Платочный микроблог")
    elementy_bloga.append(page_title)
    import psycopg2 as ps
    connection = ps.connect(host=os.getenv("DBHOST"), database=os.getenv("DBNAME"), user=os.getenv("DBUSERNAME"),
                            password=os.getenv("DBPASSWORD"), port=os.getenv("DBPORT"))
    # создание интерфейса для sql запроса
    cursor = connection.cursor()
    zapros = "SELECT * FROM Публикация ORDER BY ID ASC;"
    cursor.execute(zapros)
    while True:
        next_row = cursor.fetchone()
        if next_row:
            rjad=[]
            for element in next_row:
                rjad.append(element)
            zagolov_post=rjad[1]
            tekst_post = rjad[3]
            publikacija = components.Div(components=[components.Heading(text=str(zagolov_post), level=2),
                                                   components.Paragraph(text=str(tekst_post))])
            elementy_bloga.append(publikacija)
        else:
            break
    cursor.close()
    connection.close()
    # return components.Page(components=[components.PageTitle(text="Платочный микроблог"),
    # components.Heading(text=str(zagolov_post),level=2),
    # components.Paragraph(text=str(tekst_post)),
    # ],class_name="fs-3")
    return elementy_bloga
foto_hudozhniki_telegr=[]
data_uzory_12=[
    Uzory_Kisti_Hudozhnika(Название_Узора="Финист-ясный сокол(1985)",
    Название_Узора_2="Царевна-Лягушка",
    Название_Узора_3="Царевна-Несмеяна",
    Название_Узора_4="Ах ты, душенька, красна девица(1990)"),
    Uzory_Kisti_Hudozhnika(Название_Узора="Бал у Лариных(1989)",
                           Название_Узора_2="Барышня",
                           Название_Узора_3="Бесприданница(1990)",
                           Название_Узора_4="Злато-серебро(1990)"),
    Uzory_Kisti_Hudozhnika(Название_Узора="Старый романс(1988)",
                           Название_Узора_2="Подмосковная краса",
                           Название_Узора_3="Сударушка",
                           Название_Узора_4="Царская невеста(1990)"),
Uzory_Kisti_Hudozhnika(Название_Узора="Аметист",
                           Название_Узора_2="Златые горы",
                           Название_Узора_3="Малахит",
                           Название_Узора_4="Сиреневый туман"),
Uzory_Kisti_Hudozhnika(Название_Узора="Фаберже",
                           Название_Узора_2="850 лет Москвы",
                           Название_Узора_3="Вернисаж (1990)",
                           Название_Узора_4="Вдохновенье(1989)"),
Uzory_Kisti_Hudozhnika(Название_Узора="Возьмемся за руки, друзья(1989)",
                           Название_Узора_2="Вариант (1982)",
                           Название_Узора_3="Дездемона (1989)",
                           Название_Узора_4="Дивертисмент (1989)"),
Uzory_Kisti_Hudozhnika(Название_Узора="Ещё не вечер (1987)",
                           Название_Узора_2="Золотой улей",
                           Название_Узора_3="Зрелый возраст",
                           Название_Узора_4="Именины"),
Uzory_Kisti_Hudozhnika(Название_Узора="Кадриль(1987)",
                           Название_Узора_2="----",
                           Название_Узора_3="Кармен",
                           Название_Узора_4="Кураж"),
Uzory_Kisti_Hudozhnika(Название_Узора="Лёд и пламень(1987)",
                           Название_Узора_2="Лет до ста расти нам до старости (1988)",
                           Название_Узора_3="Маскарад(Лермонтов)(1987)",
                           Название_Узора_4="Мир дому твоему (1987)"),
Uzory_Kisti_Hudozhnika(Название_Узора="Набат(1989)",
                           Название_Узора_2="Оружейная палата",
                           Название_Узора_3="Парадокс",
                           Название_Узора_4="Покой(1989)"),
Uzory_Kisti_Hudozhnika(Название_Узора="Последний парад",
                           Название_Узора_2="Приз",
                           Название_Узора_3="Раздумье(1987)",
                           Название_Узора_4="Сказки Шахерезады"),
Uzory_Kisti_Hudozhnika(Название_Узора="Фольклор",
                           Название_Узора_2="Весна, весна, пора любви",
                           Название_Узора_3="Мороз и Солнце, день чудесный",
                           Название_Узора_4="Осенняя пора, очей очарованье"),
Uzory_Kisti_Hudozhnika(Название_Узора="Ох, лето красное, любил бы я тебя",
                           Название_Узора_2="Вологда",
                           Название_Узора_3="Воспоминания о Нагасаки",
                           Название_Узора_4="Деревенский гостинец"),
Uzory_Kisti_Hudozhnika(Название_Узора="Мурсия",
                           Название_Узора_2="Оазис(1984)",
                           Название_Узора_3="Осанна",
                           Название_Узора_4="Розовый перекат(Иваново-город первого совета)(1980)"),
Uzory_Kisti_Hudozhnika(Название_Узора="Северная Пальмира",
                           Название_Узора_2="Бирюзовое колечко(1986)",
                           Название_Узора_3="Гранатовый браслет(1986)",
                           Название_Узора_4="Жемчужное ожерелье(1986)"),
Uzory_Kisti_Hudozhnika(Название_Узора="Медальон(1986)",
                           Название_Узора_2="Розовая диадема(1986)",
                           Название_Узора_3="Серебряная музыка(1987)",
                           Название_Узора_4="Балаганчик"),
Uzory_Kisti_Hudozhnika(Название_Узора="Карусель",
                           Название_Узора_2="Петрушка",
                           Название_Узора_3="Ярмарка",
                           Название_Узора_4="В сто сорок солнц закат сиял"),
Uzory_Kisti_Hudozhnika(Название_Узора="Полдень",
                           Название_Узора_2="Сказки ночи",
                           Название_Узора_3="Алёнушка",
                           Название_Узора_4="Аленький цветочек"),
Uzory_Kisti_Hudozhnika(Название_Узора="Прекрасная",
                           Название_Узора_2="Емеля",
                           Название_Узора_3="Каменный цветок(1985)",
                           Название_Узора_4="Ковер - самолёт"),
Uzory_Kisti_Hudozhnika(Название_Узора="Кощево царство(1985)",
                           Название_Узора_2="Снегурочка",
                           Название_Узора_3="----",
                           Название_Узора_4="----"),
]

shapka_kolority=[
TablaTraktKolority(Трактовка_Таблица=traktovka_kolority[0]),
TablaTraktKolority(Трактовка_Таблица=traktovka_kolority[1]),
TablaTraktKolority(Трактовка_Таблица=traktovka_kolority[2])
]
data_symboli=[
    TablaSymboly(Название_Символа=nazv_symbolov[0],Значение_Символа=opis_symboli[0], Ассоциативная_Иллюстрация="![Прямой_крест](static/muzh.jpg)",Символ_На_Платке="![Прямой_крест](static/prjamoykrest13.jpg)"),
    TablaSymboly(Название_Символа=nazv_symbolov[1],Значение_Символа=opis_symboli[1], Ассоциативная_Иллюстрация="![Прямой_крест](static/zhenaaa.jpg)",Символ_На_Платке="![Косой_крест](static/prjamoykrest12.jpg)"),
    TablaSymboly(Название_Символа=nazv_symbolov[2],Значение_Символа=opis_symboli[2], Ассоциативная_Иллюстрация="123",Символ_На_Платке="![Квадрат](static/prjamoykrest16.jpg)"),
    TablaSymboly(Название_Символа=nazv_symbolov[3],Значение_Символа=opis_symboli[3], Ассоциативная_Иллюстрация="123",Символ_На_Платке="![Ромб](static/prjamoykrest17.jpg)"),
    TablaSymboly(Название_Символа=nazv_symbolov[4],Значение_Символа=opis_symboli[4], Ассоциативная_Иллюстрация="123",Символ_На_Платке="![Восьмиугольник](static/prjamoykrest18.jpg)"),
    TablaSymboly(Название_Символа=nazv_symbolov[5],Значение_Символа=opis_symboli[5], Ассоциативная_Иллюстрация="123",Символ_На_Платке="![Круг](static/prjamoykrest19.jpg)"),
    TablaSymboly(Название_Символа=nazv_symbolov[6],Значение_Символа=opis_symboli[6], Ассоциативная_Иллюстрация="123",Символ_На_Платке="![Алатырь](static/prjamoykrest20.jpg)")
]
data_koloryty=[
TablaColority(Cтолбец_Колорита_1="Зелёный!""[Прямой_крест](static/zeleny.jpg)",
                Cтолбец_Колорита_2="Лунный!""[Прямой_крест](static/luna.jpg)",
                Cтолбец_Колорита_3="Бирюзовый!""[Прямой_крест](static/pokrov.jpg)",
                Cтолбец_Колорита_4="Кремовый!""[Лимонный](static/krem.jpg)"),

TablaColority(Cтолбец_Колорита_1="Синий!""[Прямой_крест](static/tayna.jpg)",
                Cтолбец_Колорита_2="Черный!""[Прямой_крест](static/prjamoykrest20.jpg)",
                Cтолбец_Колорита_3="Красный!""[Прямой_крест](static/kraski.jpg)",
                Cтолбец_Колорита_4="Белый!""[Прямой_крест](static/bely.jpg)"),
TablaColority(Cтолбец_Колорита_1="Фиолетоый""![Прямой_крест](static/fiolet.jpg)",
                Cтолбец_Колорита_2="Бордовый""![Бордовый](static/bordoviy.jpg)",
                Cтолбец_Колорита_3="Оранжевый""![Прямой_крест](static/oranz.jpg)",
                Cтолбец_Колорита_4="Розовый!""[Прямой_крест](static/pozovy.jpg)"),
TablaColority(Cтолбец_Колорита_1="Серый!""[Прямой_крест](static/serost.jpg)",
                Cтолбец_Колорита_2="Коричневый""![Бордовый](static/tayna2.jpg)",
                Cтолбец_Колорита_3="Жёлтый!""[Прямой_крест](static/zholt.jpg)",
                Cтолбец_Колорита_4="Голубой!""[Прямой_крест](static/lazuri.jpg)")
]
#"Черный!""[Прямой_крест](static/prjamoykrest20.jpg)"
#"Синий!""[Прямой_крест](static/tayna.jpg)"
#"Зелёный!""[Прямой_крест](static/zeleny.jpg)"
#"Фиолетоый""![Прямой_крест](static/fiolet.jpg)"
#"Оранжевый""![Прямой_крест](static/oranz.jpg)"
#"Оранжевый""![Прямой_крест](static/oranz.jpg)"
#"Жёлтый!""[Прямой_крест](static/zholt.jpg)"
#берём сущность художника и делаем представление для отображения
from templates import Hudozhniky
data_hudozhniky=[]
for hudozhnik in Hudozhniky:
    try:
        vozrast_hudozhnika=2026-int((str(hudozhnik[2])[6:]))
    except ValueError:
        vozrast_hudozhnika ="0"
    try:
        godovzhina_hudozhnika = 2026 - int((str(hudozhnik[3])[6:]))
    except ValueError:
        godovzhina_hudozhnika="0"
    predstav_hudozhnika=Hudozhniki(Имя=hudozhnik[0],Фамилия=hudozhnik[1],Дата_Рождения=hudozhnik[2],Возраст_Лет=vozrast_hudozhnika,
    Дата_Памяти=hudozhnik[3],Годовщина_Лет= godovzhina_hudozhnika,Известные_Узоры=hudozhnik[7],Обсуждение_Творчества=hudozhnik[6],
    Фотография_1=hudozhnik[5],Фотография_2=hudozhnik[4])
    data_hudozhniky.append(predstav_hudozhnika)
#фабрика представлений узоров платков
grupi_uzory=[]
for i in range(13):
    data_uzory = []
    zapolnenije = "----"
    predstav_uzora = Uzory_Kisti_Hudozhnika(
        Название_Узора= zapolnenije,
        Название_Узора_2=zapolnenije,
        Название_Узора_3=zapolnenije,
        Название_Узора_4= zapolnenije)
    data_uzory.append(predstav_uzora)
    grupi_uzory.append(data_uzory)
from templates import Uzory
for personal_uzory in Uzory:
    data_uzory = []
    predstav_uzora=[]
    split_uzory = personal_uzory.split(",")
    del split_uzory[-1]
    zapolnenije = "----"
    if len(split_uzory) % 4 == 3:
        split_uzory.append(zapolnenije)
    if len(split_uzory) % 4 == 2:
        split_uzory.append(zapolnenije)
        split_uzory.append(zapolnenije)
    if len(split_uzory) % 4 == 1:
        split_uzory.append(zapolnenije)
        split_uzory.append(zapolnenije)
        split_uzory.append(zapolnenije)
    norm_dlina=int(len(split_uzory)/4)
    for i in range(norm_dlina
                   ):
        predstav_uzora=Uzory_Kisti_Hudozhnika(
            Название_Узора=split_uzory[0+i*4],
            Название_Узора_2=split_uzory[1+i*4],
            Название_Узора_3=split_uzory[2+i*4],
            Название_Узора_4=split_uzory[3+i*4])
        data_uzory.append(predstav_uzora)
    grupi_uzory.append(data_uzory)
data_uzory = []
zapolnenije = "----"
predstav_uzora = Uzory_Kisti_Hudozhnika(
    Название_Узора= zapolnenije,
    Название_Узора_2=zapolnenije,
    Название_Узора_3=zapolnenije,
    Название_Узора_4= zapolnenije)
data_uzory.append(predstav_uzora)
grupi_uzory.append(data_uzory)
data_hudozhniki=[Hudozhniki(Имя=hudozhnik_0[0],Фамилия=hudozhnik_0[1],Дата_Рождения=hudozhnik_0[2],Возраст_Лет=2026-int((str(hudozhnik_0[2])[6:])),
Дата_Памяти=hudozhnik_0[3],Годовщина_Лет=2026-int((str(hudozhnik_0[3])[6:])),Известные_Узоры=uzor_hudozhnika0,Обсуждение_Творчества=hudozhnik_0[6],
Фотография_1="![Слащева1](static/slazhevaAA.jpg)",Фотография_2="![Слащева22](static/slazheva222.jpg)"),
Hudozhniki(Имя=hudozhnik_1[0],Фамилия=hudozhnik_1[1],Дата_Рождения=hudozhnik_1[2],Возраст_Лет=2026-int((str(hudozhnik_1[2])[6:])),
Дата_Памяти=hudozhnik_1[3],Годовщина_Лет=0,Известные_Узоры=uzor_hudozhnika1,Обсуждение_Творчества=hudozhnik_1[6],
Фотография_1="![Слащева1](static/сотская111.jpg)",Фотография_2="![Слащева22](static/сотская111.jpg)"),
Hudozhniki(Имя=hudozhnik_2[0],Фамилия=hudozhnik_2[1],Дата_Рождения=hudozhnik_2[2],Возраст_Лет=0,
Дата_Памяти=hudozhnik_2[3],Годовщина_Лет=0,Известные_Узоры=uzor_hudozhnika2,Обсуждение_Творчества=hudozhnik_2[6],
Фотография_1="![Слащева1](static/postigovA.jpg)",Фотография_2="![Слащева22](static/postigovB.jpg)"),
Hudozhniki(Имя=hudozhnik_3[0],Фамилия=hudozhnik_3[1],Дата_Рождения=hudozhnik_3[2],Возраст_Лет=0,Дата_Памяти=hudozhnik_3[3],Годовщина_Лет=0,
Известные_Узоры=uzor_hudozhnika3,Обсуждение_Творчества=hudozhnik_3[6],
Фотография_1="![Слащева1](static/sozinovaA.jpg)",Фотография_2="![Слащева22](static/sozinovaB.jpg)"),
Hudozhniki(Имя=hudozhnik_4[0],Фамилия=hudozhnik_4[1],Дата_Рождения=hudozhnik_4[2],Возраст_Лет=0,Дата_Памяти=hudozhnik_4[3],Годовщина_Лет=0,
Известные_Узоры=uzor_hudozhnika4,Обсуждение_Творчества=hudozhnik_4[6],
Фотография_1="![Слащева1](static/shtyhin-001.jpg)",Фотография_2="![Слащева22](static/shtyhin2.jpg)"),
Hudozhniki(Имя=hudozhnik_5[0], Фамилия=hudozhnik_5[1],Дата_Рождения=hudozhnik_5[2], Возраст_Лет=0,Дата_Памяти=hudozhnik_5[3],Годовщина_Лет=0,
Известные_Узоры=uzor_hudozhnika5,Обсуждение_Творчества=hudozhnik_5[6],
Фотография_1="![Слащева1](static/utkina.jpg)", Фотография_2="![Слащева1](static/utkina.jpg)"),
Hudozhniki(Имя=hudozhnik_6[0], Фамилия=hudozhnik_6[1],Дата_Рождения=hudozhnik_6[2], Возраст_Лет=0,Дата_Памяти=hudozhnik_6[3],
Годовщина_Лет=0,Известные_Узоры=uzor_hudozhnika6,Обсуждение_Творчества=hudozhnik_6[6],
Фотография_1="![hudozhnik61](static/krasnonosovaAA.jpg)",Фотография_2="![hudozhnik62](static/krasnonosovaBB.jpg)"),
Hudozhniki(Имя=hudozhnik_7[0], Фамилия=hudozhnik_7[1],Дата_Рождения=hudozhnik_7[2],Возраст_Лет=0,Дата_Памяти=hudozhnik_6[3],
Годовщина_Лет=0,Известные_Узоры=uzor_hudozhnika7,Обсуждение_Творчества=hudozhnik_7[6],Фотография_1="![Красноносова1](static/muravjova1.jpg)",
Фотография_2="![Красноносова2](static/muravjova2.jpg)"),
Hudozhniki(Имя=hudozhnik_8[0], Фамилия=hudozhnik_8[1],Дата_Рождения=hudozhnik_8[2],Возраст_Лет=2026-int((str(hudozhnik_8[2])[6:])),
Дата_Памяти=hudozhnik_8[3],Годовщина_Лет=0,Известные_Узоры=uzor_hudozhnika8,Обсуждение_Творчества=hudozhnik_8[6],
Фотография_1="![Красноносова1](static/makaganchuk2.jpg)",Фотография_2="![Красноносова2](static/makaganchuk.jpg)"),
Hudozhniki(Имя=hudozhnik_9[0], Фамилия=hudozhnik_9[1],Дата_Рождения=hudozhnik_9[2], Возраст_Лет=0,
Дата_Памяти=hudozhnik_9[3],Годовщина_Лет=0,Известные_Узоры=uzor_hudozhnika9,Обсуждение_Творчества=hudozhnik_9[6],
Фотография_1="![Красноносова1](static/safonova.jpg)",Фотография_2="![Красноносова1](static/safonova2.jpg)"),
Hudozhniki(Имя=hudozhnik_10[0], Фамилия=hudozhnik_10[1],Дата_Рождения=hudozhnik_10[2],Возраст_Лет=2026-int((str(hudozhnik_10[2])[6:])),
Дата_Памяти=hudozhnik_10[3],Годовщина_Лет=0,Известные_Узоры=uzor_hudozhnika10,Обсуждение_Творчества=hudozhnik_10[6],
Фотография_1="![Красноносова2](static/rogatov.jpg)",Фотография_2="![Красноносова2](static/rogatov2.jpg)"),
Hudozhniki(Имя=hudozhnik_11[0], Фамилия=hudozhnik_11[1],Дата_Рождения=hudozhnik_11[2],Возраст_Лет=2026-int((str(hudozhnik_11[2])[6:])),
Дата_Памяти=hudozhnik_11[3],Годовщина_Лет=0,Известные_Узоры=uzor_hudozhnika11,Обсуждение_Творчества=hudozhnik_11[6],
Фотография_1="![Красноносова2](static/sholohova.jpg)",Фотография_2="![Красноносова2](static/sholohova2.jpg)"),
Hudozhniki(Имя=hudozhnik_12[0], Фамилия=hudozhnik_12[1],Дата_Рождения=hudozhnik_12[2], Возраст_Лет=2026-int((str(hudozhnik_12[2])[6:])),
Дата_Памяти=hudozhnik_12[3],Годовщина_Лет=2026-int((str(hudozhnik_12[3])[6:])),Известные_Узоры=uzor_hudozhnika12,Обсуждение_Творчества=hudozhnik_12[6],
Фотография_1="![Красноносова2](static/olshevskaja.jpg)",Фотография_2="![Красноносова2](static/olshevskaja2.jpg)"),
Hudozhniki(Имя=hudozhnik_13[0], Фамилия=hudozhnik_13[1], Дата_Рождения=hudozhnik_13[2],Возраст_Лет=2026-int((str(hudozhnik_13[2])[6:])),
Дата_Памяти=hudozhnik_13[3],Годовщина_Лет=0,Известные_Узоры=uzor_hudozhnika13,Обсуждение_Творчества=hudozhnik_13[6],
Фотография_1="![Красноносова2](static/kutuzov2.jpg)",Фотография_2="![Красноносова2](static/kutuzov22.jpg)"),
Hudozhniki(Имя=hudozhnik_14[0], Фамилия=hudozhnik_14[1], Дата_Рождения=hudozhnik_14[2],Возраст_Лет=2026-int((str(hudozhnik_14[2])[6:])),
Дата_Памяти=hudozhnik_14[3],Годовщина_Лет=0,Известные_Узоры=uzor_hudozhnika14,Обсуждение_Творчества=hudozhnik_14[6],
Фотография_1="![Красноносова2](static/nemeshaeva2.jpg)",Фотография_2="![Красноносова2](static/nemeshaeva22.jpg)"),
Hudozhniki(Имя=hudozhnik_15[0],Фамилия=hudozhnik_15[1],Дата_Рождения=hudozhnik_15[2],Возраст_Лет=2026-int((str(hudozhnik_15[2])[6:])),
Дата_Памяти=hudozhnik_15[3],Годовщина_Лет=2026-int((str(hudozhnik_15[3])[6:])),Известные_Узоры=uzor_hudozhnika15,Обсуждение_Творчества=hudozhnik_15[6],
Фотография_1="![Красноносова2](static/abolihinB.JPG)",Фотография_2="![Красноносова2](static/abolihin1.png)"),
Hudozhniki(Имя=hudozhnik_16[0], Фамилия=hudozhnik_16[1],Дата_Рождения=hudozhnik_16[2],Возраст_Лет=2026-int((str(hudozhnik_16[2])[6:])),
Дата_Памяти=hudozhnik_16[3],Годовщина_Лет=0,Известные_Узоры=uzor_hudozhnika16,Обсуждение_Творчества=hudozhnik_16[6],
Фотография_1="![Красноносова2](static/favoritova.jpg)",Фотография_2="![Красноносова2](static/favoritova2.jpg)"),
Hudozhniki(Имя=hudozhnik_17[0], Фамилия=hudozhnik_17[1],Дата_Рождения=hudozhnik_17[2],Возраст_Лет=2026-int((str(hudozhnik_17[2])[6:])),
Дата_Памяти=hudozhnik_17[3],Годовщина_Лет=0,Известные_Узоры=uzor_hudozhnika17,Обсуждение_Творчества=hudozhnik_17[6],
Фотография_1="![Красноносова2](static/suharevskaja1.jpg)",Фотография_2="![Красноносова2](static/suharevskajaA.jpg)"),
Hudozhniki(Имя=hudozhnik_18[0], Фамилия=hudozhnik_18[1],Дата_Рождения=hudozhnik_18[2],Возраст_Лет=2026-int((str(hudozhnik_18[2])[6:])),
Дата_Памяти=hudozhnik_18[3],Годовщина_Лет=0,Известные_Узоры=uzor_hudozhnika18,Обсуждение_Творчества=hudozhnik_18[6],
Фотография_1="![Красноносова2](static/zukova.jpg)",Фотография_2="![Красноносова2](static/zukova2.JPG)"),
Hudozhniki(Имя=hudozhnik_19[0], Фамилия=hudozhnik_19[1],Дата_Рождения=hudozhnik_19[2],Возраст_Лет=2026-int((str(hudozhnik_19[2])[6:])),
Дата_Памяти=hudozhnik_19[3],Годовщина_Лет=0,Известные_Узоры=uzor_hudozhnika19,Обсуждение_Творчества=hudozhnik_19[6],
Фотография_1="![Красноносова2](static/fadeevaA.jpg)",Фотография_2="![Красноносова2](static/fadeevaB.jpg)"),
Hudozhniki(Имя=hudozhnik_20[0], Фамилия=hudozhnik_20[1],Дата_Рождения=hudozhnik_20[2],Возраст_Лет=2026-int((str(hudozhnik_20[2])[6:])),
Дата_Памяти=hudozhnik_20[3],Годовщина_Лет=0,Известные_Узоры=uzor_hudozhnika20,Обсуждение_Творчества=hudozhnik_20[6],
Фотография_1="![Красноносова2](static/dadonov.jpg)",Фотография_2="![Красноносова2](static/dadonov2.jpg)"),
Hudozhniki(Имя=hudozhnik_21[0], Фамилия=hudozhnik_21[1],Дата_Рождения=hudozhnik_21[2],Возраст_Лет=2026-int((str(hudozhnik_21[2])[6:])),
Дата_Памяти=hudozhnik_21[3],Годовщина_Лет=2026-int((str(hudozhnik_21[3])[6:])),Известные_Узоры=uzor_hudozhnika21,Обсуждение_Творчества=hudozhnik_21[6],
Фотография_1="![Красноносова2](static/zubritski.jpg)",Фотография_2="![Красноносова2](static/zubritskiB.jpg)"),
Hudozhniki(Имя=hudozhnik_22[0], Фамилия=hudozhnik_22[1],Дата_Рождения=hudozhnik_22[2],Возраст_Лет=2026-int((str(hudozhnik_22[2])[6:])),
Дата_Памяти=hudozhnik_22[3],Годовщина_Лет=2026-int((str(hudozhnik_22[3])[6:])),Известные_Узоры=uzor_hudozhnika22,Обсуждение_Творчества=hudozhnik_22[6],
Фотография_1="![Красноносова2](static/regunova1.jpg)",Фотография_2="![Красноносова2](static/regunova2.JPG)"),
Hudozhniki(Имя=hudozhnik_23[0], Фамилия=hudozhnik_23[1],Дата_Рождения=hudozhnik_23[2],Возраст_Лет=2026-int((str(hudozhnik_23[2])[6:])),
Дата_Памяти=hudozhnik_23[3],Годовщина_Лет=0,Известные_Узоры=uzor_hudozhnika23,Обсуждение_Творчества=hudozhnik_23[6],
Фотография_1="![Красноносова2](static/litvinova1.jpg)",Фотография_2="![Красноносова2](static/litvinova2.jpg)"),
Hudozhniki(Имя=hudozhnik_24[0], Фамилия=hudozhnik_24[1],Дата_Рождения=hudozhnik_24[2],Возраст_Лет=2026-int((str(hudozhnik_24[2])[6:])),
Дата_Памяти=hudozhnik_24[3],Годовщина_Лет=0,Известные_Узоры=uzor_hudozhnika24,Обсуждение_Творчества=hudozhnik_24[6],
Фотография_1="![Красноносова2](static/belokurA.jpg)",Фотография_2="![Красноносова2](static/belokur21.jpg)"),
Hudozhniki(Имя=hudozhnik_25[0], Фамилия=hudozhnik_25[1],Дата_Рождения=hudozhnik_25[2],Возраст_Лет=2026-int((str(hudozhnik_25[2])[6:])),
Дата_Памяти=hudozhnik_25[3],Годовщина_Лет=2026-int((str(hudozhnik_25[3])[6:])),Известные_Узоры=uzor_hudozhnika25,Обсуждение_Творчества=hudozhnik_25[6],
Фотография_1="![Красноносова2](static/zinovjeva2.jpg)",Фотография_2="![Красноносова2](static/zinovjeva.jpg)"),
Hudozhniki(Имя=hudozhnik_26[0], Фамилия=hudozhnik_26[1],Дата_Рождения=hudozhnik_26[2],Возраст_Лет=2026-int((str(hudozhnik_26[2])[6:])),
Дата_Памяти=hudozhnik_26[3],Годовщина_Лет=2026-int((str(hudozhnik_26[3])[6:])),Известные_Узоры=uzor_hudozhnika26,Обсуждение_Творчества=hudozhnik_26[6],
Фотография_1="![Красноносова2](static/ryzov111.jpg)",Фотография_2="![Красноносова2](static/ryzov2.jpg)"),
]
@gamajun.get("/api/symboli",response_model=FastUI,response_model_exclude_none=True)
async def otris_symboli():
    return components.Page(components=
                            [components.Heading(text="Значение символов на платке",level=3),
                            components.Table(data=data_symboli,columns=[DisplayLookup(field="Название_Символа",title="Название_Символа"),
                                                                        DisplayLookup(field="Значение_Символа",title="Значение_Символа"),
                                                                        DisplayLookup(field="Символ_На_Платке",title="Символ_На_Платке",mode=DisplayMode.markdown),
                                                                        DisplayLookup(field="Ассоциативная_Иллюстрация",title="Ассоциативная_Иллюстрация",
                                                                                      mode=DisplayMode.markdown)
                                                                         ]),])
@gamajun.get("/api/koloriti",response_model=FastUI,response_model_exclude_none=True)
async def otris_kolority():
    return components.Page(components=
                            [components.Heading(text="Таблица колоритов платков",level=3),
                             #components.Table(data=shapka_kolority, columns=[
                                 #DisplayLookup(field="Трактовка_Таблица", title=""),
                             #]),
                            components.Paragraph(text=traktovka_kolority[0]),
                            components.Paragraph(text=traktovka_kolority[1]),
                            components.Paragraph(text=traktovka_kolority[2]),
                            components.Table(data=data_koloryty,columns=[DisplayLookup(field="Cтолбец_Колорита_1",title="",mode=DisplayMode.markdown),
                                                                        DisplayLookup(field="Cтолбец_Колорита_2",title="",mode=DisplayMode.markdown),
                                                                        DisplayLookup(field="Cтолбец_Колорита_3",title="",mode=DisplayMode.markdown),
                                                                        DisplayLookup(field="Cтолбец_Колорита_4",title="",mode=DisplayMode.markdown),
                                                                         ],),])
@gamajun.get("/api/hudozhniki",response_model=FastUI,response_model_exclude_none=True)
async def otris_hudozhnik():
    return components.Div(class_name="fs-1 text-center",
                        components=
                          [components.Heading(text="Данные художников", level=1),
                            components.Table(data=data_hudozhniki, columns=[
                                DisplayLookup(field="Имя", title="Имя",mode=DisplayMode.markdown),
                                DisplayLookup(field="Фамилия", title="Фамилия",mode=DisplayMode.markdown),
                                DisplayLookup(field="Дата_Рождения", title="Дата Рождения"),
                                DisplayLookup(field="Возраст_Лет", title="Возраст"),
                                DisplayLookup(field="Дата_Памяти", title="Дата Памяти"),
                                DisplayLookup(field="Годовщина_Лет",title="Годовщина"),
                                DisplayLookup(field="Известные_Узоры", title="Известные узоры",mode=DisplayMode.markdown),
                                DisplayLookup(field="Обсуждение_Творчества", title="Обсуждение творчества",mode=DisplayMode.markdown),
                                DisplayLookup(field="Фотография_1", title="Фотография 1",mode=DisplayMode.markdown),
                                DisplayLookup(field="Фотография_2", title="Фотография 2",mode=DisplayMode.markdown),
                                ],), ],)
@gamajun.get("/api/hudozhniky",response_model=FastUI,response_model_exclude_none=True)
async def otris_hudozhnik():
    return components.Div(class_name="fs-6 text-center",
                        components=
                          [components.Heading(text="Данные художников", level=1),
                            components.Table(data=data_hudozhniky, columns=[
                                DisplayLookup(field="Имя", title="Имя",mode=DisplayMode.markdown),
                                DisplayLookup(field="Фамилия", title="Фамилия",mode=DisplayMode.markdown),
                                DisplayLookup(field="Дата_Рождения", title="Дата_Рождения"),
                                DisplayLookup(field="Возраст_Лет", title="Возраст_Лет"),
                                DisplayLookup(field="Дата_Памяти", title="Дата_Памяти"),
                                DisplayLookup(field="Годовщина_Лет",title="Годовщина_Лет"),
                                DisplayLookup(field="Известные_Узоры", title="Известные_Узоры",mode=DisplayMode.markdown),
                                DisplayLookup(field="Обсуждение_Творчества", title="Обсуждение_Творчества",mode=DisplayMode.markdown),
                                DisplayLookup(field="Фотография_1", title="Фотография_1",mode=DisplayMode.markdown),
                                DisplayLookup(field="Фотография_2", title="Фотография_2",mode=DisplayMode.markdown),
                                ],), ],)
@gamajun.get("/api/hudozhniki/zlata",response_model=FastUI,response_model_exclude_none=True)
async def otris_ZlatY():
    return components.Div(class_name="fs-2 text-center",
                        components=
                          [components.Heading(text="Название и изображения платков кисти Златы Александровны Ольшевской", level=1),
                            components.Table(data=data_uzory_12, columns=[
                                DisplayLookup(field="Название_Узора", title=""),
                                DisplayLookup(field="Название_Узора_2", title=""),
                                DisplayLookup(field="Название_Узора_3", title=""),
                                DisplayLookup(field="Название_Узора_4", title=""),
                                ],), ],)
@gamajun.get("/api/hudozhniki/{id_hudozhika}",response_model=FastUI,response_model_exclude_none=True)
async def otris_uzorov(id_hudozhika: int):
    for hudozhnik in Hudozhniky:
        if hudozhnik[8]== id_hudozhika:
            return components.Div(class_name="fs-2 text-center",
                        components=
                          [components.Heading(text=f"Название и изображения платков кисти {hudozhnik[9]}", level=1),
                            components.Table(data=grupi_uzory[id_hudozhika], columns=[
                                DisplayLookup(field="Название_Узора", title=""),
                                DisplayLookup(field="Название_Узора_2", title=""),
                                DisplayLookup(field="Название_Узора_3", title=""),
                                DisplayLookup(field="Название_Узора_4", title=""),
                                ],), ],)
    return components.Div(class_name="fs-2 text-center",
                          components=[components.Heading(text="Художник не найден", level=1),
                                      components.Link(components=[components.Text(text="К ТАБЛИЦЕ ХУДОЖНИКОВ")],
                                    on_click=GoToEvent(url="https://pulherija-c47cb3169d8b.herokuapp.com/gamajun/hudozhniki"))])
from fastapi.staticfiles import StaticFiles
gamajun.mount("/static",StaticFiles(directory="static"))
from templates import nazv_symbolov,opis_symboli,traktovka_kolority
@gamajun.middleware("http")
async def visitor_metrics(request:Request,call_next):
    #получаю IP пользователя
    сlient_ip=request.client.host if request.client else None
    resource_path=str(request.url)
    resource_path_splitted=resource_path.split("/")
    vremja=datetime.now(tallinn_tz)
    response = await call_next(request)
    vremja_2=datetime.now(tallinn_tz)
    status_code = response.status_code
    oper_time = vremja_2 - vremja
    if "static" in resource_path_splitted:
        return response
    elif "root" in resource_path_splitted:
        return response
    elif "localhost:800" in resource_path_splitted:
        return response
    elif "api" not in resource_path_splitted:
        return response
    # вывод тяжёлой задачи в фон
    else:
        message = f"время посещения -> {vremja}; ip пользователя -> {сlient_ip}; адрес ресурса -> {resource_path}; статус -> {status_code}; время исполнения ->{oper_time}"
        await registr_visit(message)
        await DB_registr_visit(message)
        return response
    #if "static" in resource_path_splitted:
        #else:
        #message=f"время посещения -> {vremja}; ip пользователя -> {сlient_ip}; адрес ресурса -> {resource_path}; статус -> {status_code}; время исполнения ->{oper_time}"
        #async with broker:
            #await broker.publish(message=f"{message}", queue="PLATOKY")
        #return response
#переадрессация для включения фронта
@gamajun.get('/{path:path}')
def gamajun_root() -> HTMLResponse:
    return HTMLResponse(prebuilt_html(title='Твой путеводитель по Шалемании',api_root_url='/gamajun/api',api_path_strip='/gamajun'))
@gamajun.post('/{path:path}')
def gamajun_root2() -> HTMLResponse:
    return HTMLResponse(prebuilt_html(title='Твой путеводитель по Шалемании',api_root_url='/gamajun/api',api_path_strip='/gamajun'))
from fastapi.middleware.cors import CORSMiddleware
gamajun.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

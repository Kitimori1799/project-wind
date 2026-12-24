
from pathlib import Path
from just_playback import Playback
import time
import keyboard
from tkinter import *
import threading
from PIL import Image, ImageTk, ImageOps
from mutagen.easyid3 import EasyID3
from mutagen.mp3 import MP3
import io
from tkinter import filedialog
import shutil



                                                           #===========переменные===========

sw = True   # ограничитель для перехода на следующий трек

all_song_hight = 0

scroll_hight = 440
list_hight = 450
slider_hight = 0



Space_past = False   # ограничители для cont butt
Down = False
Up = False


ignore_click = False  #ограничитель для воспроизведения

number_track = 0
y_list=5                                                  
id_for_song = 0





def namelist():             #список файлов вывод в консоль
    for n in mp3_files: 
        print(n.name)



def toggle(event=None):
    global number_track, ignore_click
    ignore_click = True
    if not Player.active:
        Player.load_file(str(mp3_files[number_track]))
        load_metadata_tread()
        Player.play()
        play_button.config(image=tk_pause)
        update_ui_selection(number_track)
                 
    elif Player.paused:
        Player.resume()
        play_button.config(image=tk_pause)
    else:
        Player.pause()
        play_button.config(image=tk_play)
    window.after(100, lambda *args: globals().update(ignore_click=False))

def down():
    global number_track, sw
    number_track +=1
    if number_track > len(mp3_files) - 1:
        number_track = 0
    Player.stop()
    Player.load_file(str(mp3_files[number_track]))
    load_metadata_tread()
    Player.play()
    play_button.config(image=tk_pause)
    update_ui_selection(number_track)
    sw = True

def up():
    global number_track
    number_track -=1
    if number_track < 0:
        number_track = len(mp3_files) - 1
    Player.stop()
    Player.load_file(str(mp3_files[number_track]))
    load_metadata_tread()
    Player.play()
    play_button.config(image=tk_pause)
    update_ui_selection(number_track)


old_tag = "song_-1"

def update_ui_selection(track_index):                                           #обновление подсветки трека
    global ignore_click, old_tag
    ignore_click = True


    tag_index = track_index
    tag = "song_" + str(track_index)


    if old_tag != tag:
        try:
            listmp3.itemconfig(old_tag, fill="#0c1114")
            old_tag = tag
        except:
            pass



    listmp3.itemconfig(tag, fill='#1c272e')
    window.after(100, lambda *args: globals().update(ignore_click=False))



def song_select(*args):                                                   #функция для прослушивания клика по canvas
    global number_track, ignore_click
    if ignore_click:
             return
    
    tag = listmp3.gettags("current")

    if not tag:
        return

    track_index = int(tag[0].split("_")[1])


    if track_index == number_track:
        if Player.paused:
                Player.resume()
                play_button.config(image=tk_pause)
                return
        elif Player.active and not Player.paused:
                Player.pause()
                play_button.config(image=tk_play)
                return
    
            
                    
    number_track = track_index
    Player.stop()
    Player.load_file(str(mp3_files[number_track]))
    load_metadata_tread()
    Player.play()
    play_button.config(image=tk_pause)
    update_ui_selection(track_index)

def control_buttons():                                                                     # ==взаимодействие с кнопками==
    global Down, Up, Space_past, number_track, ignore_click
    while True:


        Space_now = keyboard.is_pressed('Space')                         #Space
        if Space_now and not Space_past:
           toggle()
        Space_past = Space_now
        
        
        
        Down_now = keyboard.is_pressed("Down")                          #down
        if Down_now and not Down:
            down()
        Down = Down_now


        Up_now = keyboard.is_pressed("Up")
        if Up_now and not Up:                                                  # Up
                up()
        Up = Up_now


        if keyboard.is_pressed('Esc'):                                          #Esc
            Player.stop()
            break
        time.sleep(0.05)



    


def load_metadata_tread():
    try:
        audio = EasyID3(mp3_files[number_track])
        local_title = audio.get('title', ['Неизвестно'])[0]
        ll = len(local_title)
        if ll > 17:
            if ll > 35:
                local_title = local_title[0:37] + "..."
            title.place(x=410, y=615)
            title2.place(x=410, y=644)
        else:
            if ll > 7:
                title.place(x=450, y=615)
                title2.place(x=450, y=644)
            else:
                title.place(x=500, y=615)
                title2.place(x=500, y=644)
        title.config(text=local_title)
    except:
        audio = 'Неизвестно'

    try:
        local_title2 = audio.get('artist', ['Неизвестно'])[0]
        if len(local_title2) > 40:
            local_title2 = local_title2[0:40] + "..."
        title2.config(text=local_title2)
    except:
        audio = 'Неизвестно'

    found_cover = False

    try:

        audio = MP3(mp3_files[number_track])
        if audio.tags:
            for tag in audio.tags.values():
                if tag.FrameID == 'APIC':
                    image_data = io.BytesIO(tag.data)
                    img = Image.open(image_data)
                    img = ImageOps.fit(img, (450, 450), Image.Resampling.LANCZOS)
                    tk_img =ImageTk.PhotoImage(img)
                    cover.config(image=tk_img)
                    cover.image = tk_img
                    found_cover = True
                    break

        if found_cover == False:
            pill_cover = Image.open(img_path/"dark_cover.png")
            pill_cover = pill_cover.resize((450, 450), Image.Resampling.NEAREST)
            tk_cover = ImageTk.PhotoImage(pill_cover)
            cover.config(image=tk_cover)
            cover.image = tk_cover

            
    except Exception as e:
        print(f"Ошибка чтения обложки: {e}")
        pill_cover = Image.open(img_path/"dark_cover.png")
        pill_cover = pill_cover.resize((450, 450), Image.Resampling.NEAREST)
        tk_cover = ImageTk.PhotoImage(pill_cover)
        cover.config(image=tk_cover)
        cover.image = tk_cover




def update_pos_bar():
    if Player.active and not Player.paused:
        duraction = Player.duration
        curr_pos = Player.curr_pos
        if Player.active and not Player.paused:

            procent_pos = curr_pos/duraction
            x = procent_pos*1200

            bar.coords(linebar, 0, 10, x, 10)
    window.after(1500, update_pos_bar)

def update_bar_time():
    if Player.active and not Player.paused:
        duraction = Player.duration
        curr_pos = Player.curr_pos

        dur_song_min = (int(duraction) // 60)
        dur_song_sec = (int(duraction) % 60)

        cur_song_min = (int(curr_pos) // 60)
        cur_song_sec = (int(curr_pos) % 60)

        song_time.config(text= f"{cur_song_min}:{cur_song_sec:02}" + "/" + f"{dur_song_min}:{dur_song_sec:02}") #счет времени
    window.after(200, update_bar_time)


def update_numbertrack():
    global sw
    if Player.active and not Player.paused:
        duraction = Player.duration
        curr_pos = Player.curr_pos


        if duraction-curr_pos < 0.50:           #исправление бага отрисовки бара
            bar.coords(linebar, 0, 10, 1200, 10)

        

        
        if Player.active and not Player.paused and sw: #переключение трека
            try:
                if 0 < (duraction-curr_pos) < 1.2:
                    sw = False
                    window.after(3000, down)
            except:
                pass
    window.after(250, update_numbertrack)




def drag_barline(event):

    bar.coords(linebar, 0, 10, event.x, 10)
    Player.seek((event.x/1200) * Player.duration)




def scroll_general():
    global slider_hight, truey, mp3_files, mpfoldread
    half_sl = int(slider_hight/2)
    if truey < 0 + half_sl:
        truey = 0 + half_sl
    if truey > 440 - half_sl:
        truey =  440 - half_sl
    
    
        
    scroll.coords(scroll_rectungle, 0, truey - half_sl, 15, truey + half_sl)
    
    
    pr = (truey - half_sl) / (440)
    
    
    listmp3.yview_moveto(pr)
    



def move_scroll(event):
    global truey
    truey = event.y
    scroll_general()



def move_scroll_wheel(event):
    global truey

    delta = event.delta
    
    if delta < 0:
        truey +=20
    elif delta > 0:
        truey -= 20

    scroll_general()

def add_track(event=None):
    global mp3_files, number_track, y_list, id_for_song
    file = filedialog.askopenfilename()
    if not file:
        return



    old_path = mp3_files[number_track]

    id_for_song = 0
    y_list = 5

    shutil.copy2(file, mpfoldread)
    mp3_files = list(mpfoldread.rglob('*.mp3'))
    load_mains_tracks()
    size_scroll()


    if old_path in mp3_files:
        number_track = mp3_files.index(old_path)
    else:
        number_track = 0

    update_ui_selection(track_index=number_track)



def load_mains_tracks():
    listmp3.delete("all")
    global y_list, id_for_song, mp3_files
    for track in mp3_files:
        audio = EasyID3(track)
        local_title = audio.get('title', ['Неизвестно'])[0]           
        custom_song_tag = f"song_{id_for_song}"
        custom_text_tag = f"text_{id_for_song}"
    
        listmp3.create_rectangle(0, y_list, 450, y_list +60,
                            fill="#0c1114",
                            tags=custom_song_tag)

        listmp3.create_text(5, y_list + 40,
                        font=('Arial', 14, 'bold'),
                        text=local_title,
                        fill="#ffffff",
                        anchor="w",
                        tags=custom_text_tag)



        y_list += 65
        id_for_song +=1

    listmp3.config(scrollregion=listmp3.bbox("all"))
    


def size_scroll():
    global all_song_hight, slider_hight
    bbox = listmp3.bbox("all")
    all_song_hight = bbox[3]
    if all_song_hight > list_hight:
        slider_hight = int((list_hight / all_song_hight) * scroll_hight)

        scroll.coords(scroll_rectungle, 0, 0, 15, slider_hight)
#------------------------------------------------------------------------------------------------


user = Path.home()   # индивидуальный путь
mpfoldread = user/'Music'   #итоговый путь

mp3_files = list(mpfoldread.rglob('*.mp3'))  #пути всех файлов

Player = Playback() #плеер


base_dir = Path(__file__).resolve().parent   #ауть к папке программы
img_path = base_dir/'icon'






window = Tk()                             #===окно===
window.geometry("1200x700")
window.title("wind mp3 player")
window.config(bg=("#0c1114"))

window.bind_class("Button", "<space>", lambda e: "break")




listmp3 = Canvas(window,
                 bg='#1c272e',
                 bd=0,
                 highlightthickness=0)
listmp3.place(x=650 ,y=140, width=450, height=450)







frame_buttons_control = Frame(window, bg="#0c1114")       #рамка кнопок интерфейса
frame_buttons_control.place(x=820, y=600, width=400, height=140)


pil_play = Image.open(img_path/'play.png')                                                          #=======кнопки в интерфейсе========
pil_play = pil_play.resize((60, 60),  Image.Resampling.LANCZOS)                                     
tk_play = ImageTk.PhotoImage(pil_play)

pil_pause = Image.open(img_path/'pause.png')
pil_pause = pil_pause.resize((65, 65), Image.Resampling.LANCZOS)
tk_pause = ImageTk.PhotoImage(pil_pause)


play_button = Button(frame_buttons_control, command=toggle, takefocus=0,                    
                     bg="#0c1114",
                     bd=0,
                     activebackground="#0c1114",
                     activeforeground="white",
                     image=tk_play)                                    
play_button.place(x=200, y=10, width=60, height=60)



pil_up = Image.open(img_path/'up.png')
pil_up = pil_up.resize((40, 40),  Image.Resampling.LANCZOS)                                     
tk_up = ImageTk.PhotoImage(pil_up)
up_button = Button(frame_buttons_control,
                   command=up,
                   takefocus=0,
                   image=tk_up,
                   bg="#0c1114",
                   bd=0,
                   activebackground="#0c1114")
up_button.config(text="Up")
up_button.place(x=125, y=15, width=55, height=55)


pil_down = Image.open(img_path/'down.png')
pil_down = pil_down.resize((40, 40),  Image.Resampling.LANCZOS)                                     
tk_down = ImageTk.PhotoImage(pil_down)
down_button = Button(frame_buttons_control,
                   command=down,
                   takefocus=0,
                   image=tk_down,
                   bg="#0c1114",
                   bd=0,
                   activebackground="#0c1114")
down_button.config(text="Up")
down_button.place(x=285, y=15, width=55, height=55,)




Add_track = Label(bd=0,
                    borderwidth=0,
                    bg="#3D4844",
                    highlightthickness=0,
                    font=("Arial", 14),
                    foreground="white",
                    text="Загрузить трек")
Add_track.place(x=30, y =30, width=150, height=50)


                                                                     #========метаданные в интерфейсе==========

cover = Label(bg="#0c1114")
cover.place(x=100, y=120)
pill_cover = Image.open(img_path/"dark_cover.png")
pill_cover = pill_cover.resize((450, 450), Image.Resampling.NEAREST)
tk_cover = ImageTk.PhotoImage(pill_cover)
cover.config(image=tk_cover)


title = Label(fg="#ffffff",             #имя песни
              bg="#0c1114",
              font=("Arial", 18)
              )
title.place(x=420, y=615)

title2 = Label(fg="#8a8a8a",           #автор
              bg="#0c1114",
              font=("Arial", 15)
              )
title2.place(x=420, y=644)

                                                                   #=======перемотка=======
bar = Canvas(bd=0,
               bg="#0c1114",
               borderwidth=0,
               highlightthickness=0
               )
bar.place(x=0, y=580, width=1200, height=20)


bar.create_line(0, 10, 1200, 10, fill="#8a8a8a", width=2)

linebar = bar.create_line(0, 10, 0, 10, fill="#ffffff", width=2)

song_time = Label(bg="#0c1114",
                  borderwidth=0,
                  text=" 0.00 / 0.00",
                  fg="#8a8a8a",
                  font=("Arilal", 13))
song_time.place(x=40,y =635)

                                                            #============прокрутка списка==========



listmp3.update()
scroll = Canvas(bg="#0c1114",
                borderwidth=0,
                highlightthickness=0)
scroll.place(x=1110, y =140, width=15, height=440)


scroll_rectungle = scroll.create_rectangle(0, 0, 0, 0, fill="#8a8a8a")







Add_track.bind('<Button-1>', add_track)
cover.bind('<Button-1>', toggle)
                                             
bar.bind('<Button-1>', drag_barline)
bar.bind('<B1-Motion>', drag_barline)

listmp3.bind('<Button-1>', song_select)

scroll.bind("<B1-Motion>", move_scroll)
scroll.bind("<MouseWheel>", move_scroll_wheel)
listmp3.bind("<MouseWheel>", move_scroll_wheel)

t = threading.Thread(target=control_buttons, daemon=True)


load_mains_tracks()
size_scroll()
truey = 0 + slider_hight/2 
scroll_general()

update_numbertrack()
update_pos_bar()
update_bar_time()



t.start()


window.mainloop()


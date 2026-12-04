from tkinter import *
from pathlib import Path
from just_playback import Playback
from mutagen.easyid3 import EasyID3

def song_select(event):
    tag = listmp3.gettags("current")
    track_index = int(tag[0].split("_")[1])
    Player.load_file(mp3_files[track_index])
    Player.play()
    print(track_index)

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

listmp3 = Canvas(window, bg='#1c272e')
listmp3.place(x=50 ,y=100, width=500, height=450)



y_list=5
id_for_song = 0


for track in mp3_files:
    audio = EasyID3(track)
    local_title = audio.get('title', ['Неизвестно'])[0]
    custom_tag = f"song_{id_for_song}"

    
    listmp3.create_rectangle(5, y_list, 495, y_list +70,
                            fill="#0c1114",
                            tags=custom_tag)

    listmp3.create_text(5, y_list + 40,
                        font=('Arial', 15),
                        text=local_title,
                        fill="#ffffff",
                        anchor="w",
                        tags=custom_tag)

    y_list += 74
    id_for_song +=1

window.bind("<Button-1>", song_select)


window.bind()

window.mainloop()
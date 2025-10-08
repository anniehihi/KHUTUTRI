from telegram.ext import Application, CommandHandler
from config import TOKEN
from commands.start import start, help_cmd
from commands.user import set_x_username, setx_list, my_links, edit_link, check_setx
from commands.links import post_link, shift_links, list_links
from commands.games import raffle, battle_raffle, zombie_game
from commands.check_reply import check_reply
from commands.meme import add_meme, edit_meme, del_meme, list_meme
from commands.admin import delete_link, ban_user
def main():
    app = Application.builder().token(TOKEN).build()

    # register handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("setx", set_x_username))
    app.add_handler(CommandHandler("checksetx", check_setx))
    app.add_handler(CommandHandler("setxlist", setx_list))
    app.add_handler(CommandHandler("post", post_link))
    app.add_handler(CommandHandler("shift", shift_links))
    app.add_handler(CommandHandler("list", list_links))
    app.add_handler(CommandHandler("mylinks", my_links))
    app.add_handler(CommandHandler("editlink", edit_link))
    app.add_handler(CommandHandler("raffle", raffle))
    app.add_handler(CommandHandler("battle", battle_raffle))
    app.add_handler(CommandHandler("zombie", zombie_game))
    app.add_handler(CommandHandler("checkreply", check_reply))
    app.add_handler(CommandHandler("addmeme", add_meme))
    app.add_handler(CommandHandler("editmeme", edit_meme))
    app.add_handler(CommandHandler("delmeme", del_meme))
    app.add_handler(CommandHandler("listmeme", list_meme))
    app.add_handler(CommandHandler("deletelink", delete_link))
    app.add_handler(CommandHandler("banuser", ban_user))
    print("🤖 Bot running...")
    app.run_polling()

if __name__ == "__main__":
    main()

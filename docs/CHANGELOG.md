# Changelog

Notes for versions up to 1.7.2 are on the [Releases](https://github.com/aktalaybilisim/TranslateForever/releases) page.

## 1.10.0 (2026-12-30)

- **Move and resize the chat buttons in Edit Mode** (Esc > Edit Mode): the Translate, Desktop and Ready buttons have
  a box there, with a place and a size (50 to 150%) for each layout, magnets, and a "when to show" choice (always, out
  of combat, in a group or raid, in dungeons and raids). Reset Position, or dragging the box next to the chat tabs,
  sticks them to the tabs again. The lock and the old drag still work, and a place you saved before stays.
- **Follows the theme of PWui Forever** (WoW Forever): where that addon is installed, the borders of TranslateForever's
  boxes and its two windows take the theme you chose there (dark, bronze, class colour or your own).
- **Translations show up with Chattynator.** Clicking a language link in Chattynator's chat windows wrote the
  translation to a chat window that addon keeps invisible. It now appears in the chat like everywhere else.
- **Translate the recent messages with one key.** "Translate recent messages" in the window, `/tf batch` or a key of
  your choice translates the last 10 untranslated chat messages at once and puts the translations in place of the
  messages. Press again for older ones. Messages in your own language are skipped. The desktop program has to be
  updated too.
- **Your messages are sent in battlegrounds, boss fights and combat again.** There WoW Forever and Retail refuse a
  message whose text an addon has changed ("Interface action failed because of an AddOn") and the message was lost. The
  addon now leaves the text alone at those times: the desktop program types the translation and it goes out as it is.
  Item links in such a message arrive as plain names, and without the desktop program your message goes out as you
  typed it.
- The addon no longer opens the chat box by itself at those times, and if the game still blocks a message, it says so
  and that `/reload` brings the chat back.
- **Known messages can show up already translated** (off by default: "Show known messages translated" in the settings,
  or `/tf instant`). Messages translated before and short phrases the dictionary fully knows appear in your language
  right away, without the desktop program.
- A translated line ends with a green tag, `[>EN]`. Click it to see the original in the same line, click again to go
  back. With Chattynator, translations and originals are written as new lines instead.
- An error of the translation service ("translation failed: ...") is no longer kept in the translation memory, where it
  came back each time the same message was clicked.
- A word the dictionary leaves out in your language ("the", for example) no longer gives an empty translation.
- Google no longer translates the names of items, quests and spells in [brackets], so they stay clickable links in the
  translated line.

## 1.9.0 (2026-12-25)

- **Three more AI services with free usage** in the desktop program: Cloudflare Workers AI, OpenRouter and Z.ai, next to
  Groq and Google Gemini. Each needs your own key; Cloudflare also asks for your account ID, and a pasted dashboard link
  works too. The settings window shows what each service gives for free.
- **Claude (Anthropic) is a ready choice too**, with your own API key from the Claude Console. It is paid, and the
  settings window says so. It is asked through Claude's own API. A step-by-step guide to every service is in the README.
- **Backup services.** If the chosen service reaches its limit or does not answer, the other free services you entered a
  key for are tried, and Google Translate last. The wait does not get longer, a service that reached its limit is left
  alone for a while, and paid services are never used as a backup. The settings window shows the order and has a box to
  turn this off.
- **Every service keeps its own key.** Changing the service used to leave the old key in the box, where it could be sent
  to the new service. Coming back to a service no longer asks for its key again.
- Error messages say what happened: key not accepted, no credit left, usage limit reached, address or model not found.
- **Quest translations for other addons' quest pages.** An addon that draws its own quest page can now show the
  translation and a language button there (`TranslateForeverAPI`, described at the end of `Quest.lua`). Navigator
  Forever's quest page is the first to use it; it needs a version of Navigator Forever newer than 0.6.4.

## 1.8.2 (2026-12-24)

- **Whispers no longer stay on the clipboard.** Where the addon cannot write a `/w Name` command (whispers to Battle.net
  friends, and whispers whose name the game hides from addons), the translation was only put on the clipboard and had to
  be pasted with Ctrl+V. It is now typed and sent like any other message.
- If you switch to another person or channel while such a translation is on its way, it is not sent; a chat line says so
  and the translation stays on the clipboard.

## 1.8.1 (2026-12-19)

- **Amounts in offline quest texts stand next to the right item.** The quest packs do not contain the amounts ("bring 10
  ..."); the addon takes them from the game. Where a quest lists its amounts in an unusual order, two of them could be
  swapped, and a description that names only the second amount could lose it. The amounts are now read from the text the
  game shows, in the order they are written there.
- If that text does not settle which amount is which, the game's objective list is used; an amount that is still unknown
  is left out instead of guessed.

## 1.8.0 (2026-12-19)

- **The minimap button can be hidden.** Shift + left-click on it hides it, and a chat line says how to bring it back:
  `/tf minimap`, or the new box "Show the minimap button" on the Settings tab of the window and on the options page
  (Options > AddOns > TranslateForever). It is shown until you hide it, and it comes back where it was.
- **The minimap button starts at a new place,** on the upper left of the minimap, so that it no longer covers the buttons
  of our other addons. If you have dragged it, it stays where you put it; if you never did, it moves there once.
- The button's tooltip says how to hide it.
- The button follows the edge of a square minimap when another addon changes the minimap's shape.
- **Your own message is no longer saved as the translation of another.** If you wrote a second message while the first was
  being translated, the second could be stored as its translation and sent in its place the next time. Only text that the
  desktop program typed is stored now, for the message it belongs to. This works with every version of the desktop program.
  Wrong pairs saved earlier stay until you clear them: Settings tab > Clear memory.
- With "Translate" on, a second message written while the first is being translated is translated too.
- **The keyboard comes back when a fight starts.** While a translation was awaited, ability and movement keys went into
  a hidden text box for up to 6.5 seconds (15 for quests). A fight now cancels the wait, and so does clicking a text box
  (needs the new desktop program: an older one would still type its answer and open the chat in the middle of the fight).
- The missing part of a quest page that is asked for without a click holds the keyboard for 4 seconds at most, and lets go
  as soon as the quest window closes (needs the new desktop program).
- **The desktop program drops a cancelled request.** After Esc it still pressed Ctrl+A, Ctrl+V and Enter in the game, which
  could replace what you were writing. (Desktop program.)
- **"The desktop program is not responding" is no longer shown while it is running.** If it could not type a line (too
  long, too late, or a key was held down), the addon says so, and does not switch to the dictionary for a minute. If you
  are writing another message by then, it is not overwritten.
- Clicking the language link of a long message no longer makes the game stutter, and "Add to dictionary" no longer
  freezes it: the work is spread over many frames, and translations that were added before are skipped.
- Dragging the minimap button no longer refreshes every open window on every frame.
- The wheel key cannot be changed or removed in combat, where the game blocks it; a message says so.
- Quest texts missing from a quest pack are no longer collected in the saved data. (A developer can switch it on with
  `/tf collect`.)
- The desktop program copies half as many pictures of the screen corner, so it sees a request sooner. (Desktop program.)

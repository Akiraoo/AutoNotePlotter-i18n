# Making a language pack

This guide explains how to translate the screens of Auto Note Plotter (ANP) into another language. If you are a translator,
this page is all you need to make and share a language pack. You do not need to modify or redistribute the app.
日本語: [language-packs.md](language-packs.md)

The app includes Japanese (the default), English and Chinese (Simplified and Traditional). Other languages become available when you install a language pack made as
described here.

## 1. What a language pack is

- **A single flat JSON file.** Its content is one level of `{"key": "translated text", …}` (no nesting). Use UTF-8.
- **The file name is the language code**: `<code>.json` (e.g. `ko.json`, `zh-Hant.json`, `pt-BR.json`). The code may use letters,
  digits, `-` and `_` (up to 32 characters).
- Each key is a fixed name for one text on the screen (e.g. `top.gen` = "Regenerate" in the top bar). Keep the app's keys as they are
  and translate only the values.

```json
{
 "lang.name": "한국어",
 "lang.author": "your name",
 "lang.for": "v2.0.0",
 "top.gen": "(translation of “Regenerate”)",
 "top.setup": "(translation of “Setup”)"
}
```

## 2. Export a template (the list of texts to translate)

The app writes out a "template" that lists every text to translate.

1. Click **Setup** in the app's top bar.
2. In the **6. Language** section, click **Export template**.
3. `template.<code>.json` is written to the pack folder (see "Where packs are kept" in section 5). The code is the current screen
   language (e.g. `template.en.json` when the screen is in English). **Open pack folder** opens that folder.

The template has the same form as a language pack.

- Right before each key there is a note line `"//<key>": "ja: <Japanese> ｜ en: <English>"` (Japanese and English samples).
- The values are the translations of the current screen language. Exported from the Japanese screen, the values are empty; exported
  from the English screen, they contain the English text. Replace them with your translation. If you leave untranslated values
  empty, the "translated" count in the list stays accurate.
- `lang.for` contains the version of the app that wrote the template.
- `//about` and `//howto` at the top are explanatory notes.

When you are done, rename the file to `<code>.json` (e.g. `ko.json`). A name with two dots such as `template.ko.json` is not read
as a language pack.

If you prefer the source, the repository's [`lang/en.json`](../lang/en.json) (English) and [`lang/ja.json`](../lang/ja.json)
(keys with the Japanese text) are also available.

## 3. Rules for writing a pack

### Reserved keys

| Key | Content |
|---|---|
| `lang.name` | The language name shown in the list, written in that language (e.g. `한국어`). If missing, the code is shown. |
| `lang.author` | The author's name (the "Author" column in the list). |
| `lang.for` | The app version the pack was made for (shown in the list as "(for v2.0.0)"). |

These three are not counted as translations.

### Values

- Keys starting with `//` are notes and are not read.
- An empty value `""` means "not translated" (another language's text is shown, in the order of section 4).
- Values must be strings. Numbers, arrays and objects are skipped.
- **Values containing `<` are discarded** (skipped), because some texts go into the screen's HTML. Use `( )`, quotation marks and so on
  when you need brackets.
- A value can be up to 4000 characters and a file up to 4 MB. Longer values are skipped, and larger files are not read.
- Keys may contain only letters, digits and dots. Keys of any other form are skipped. Keys that the app does not have are not counted
  or used.
- The number of skipped values appears in the list as "unusable translations skipped: n".

### Placeholders `{name}`

Parts enclosed in `{ }`, such as `{n}`, `{name}` or `{err}`, are "placeholders" where the app inserts a number or a name.

- Keep each placeholder in your translation without changing the name inside. You may move it to fit your language's word order.
- If you remove a placeholder, the number or name that belongs there will not appear on the screen. A placeholder name the app does
  not know is shown as the literal `{…}` text.

### Formatting marks

Some texts contain marks that change how they look. Keep the same marks, nested the same way, only where the original text
(Japanese or English) has them.

| Mark | Look |
|---|---|
| `{b}…{/b}` | Bold |
| `{i}…{/i}` | Italic |
| `{small}…{/small}` | Small text |
| `{code}…{/code}` | Code font |
| `{sub}…{/sub}` | Dimmed text |
| `{bad}…{/bad}` | Warning color |
| `{ok}…{/ok}` | "Done" color |
| `{br}` | Line break (used on its own) |

If the pairs (`{b}` and `{/b}` and so on) do not match in a translation, that translation is not used and the app's Japanese text
is shown instead.

We recommend leaving names such as Auto Note Plotter, ANP, NLM, Beat Saber and BeatLeader untranslated.

## 4. How untranslated texts are shown

For a text that the selected language's pack does not have (missing key, empty value or skipped value), the app looks in this order
and shows the first one it finds:

1. The pack for the selected language
2. English (the English included with the app; if you put an `en.json` in the pack folder, that comes first)
3. Japanese (the app's original text)

In other words, untranslated texts are shown in English.

## 5. Installing and choosing a pack

1. In **Setup** → **6. Language**, click **Install language pack…** and choose the pack's JSON file.
2. When it is installed, the app reports "Installed “name” (code): n of m translated." and asks "Switch to this language?".
   Click **Switch** to reload the screen in that language.
3. To switch later, choose it in **Screen language** in the same section. A language with untranslated texts is shown as
   "name (n/m translated)".

- "Automatic (Windows display language: …)" only chooses between Japanese and English (Japanese on a Japanese Windows, English
  otherwise). Choose an installed language yourself.
- Installing a pack with the same code replaces the previous pack.
- Files on a network location (`\\server\…`) cannot be installed. Copy the file to a drive of this PC first.
- If the app says "This file contains no translations for this app", the keys do not match the app's keys (check the key names).
- If you delete the pack of the selected language from the pack folder, the app goes back to the same language as "Automatic".

### Where packs are kept (the pack folder)

Installed packs are copied into the app's **pack folder**. **Open pack folder** opens it.

- The pack folder is the `lang` folder next to the app's settings file (`%LOCALAPPDATA%\AutoNotePlotter\lang\` in the distributed app).
  It is outside the app folder and the work folder, so updating the app does not remove it.
- Templates (`template.<code>.json`) are written here too.
- You may edit the files in the pack folder directly. Changes take effect the next time the screen is reloaded (for example, when you
  reopen the app).
- If you put an `en.json` or `ja.json` in the pack folder, you can reword the app's own English or Japanese texts, key by key.

## 6. When the app is updated

- New versions add texts (keys) and sometimes change keys. Texts whose keys are missing from your pack are shown in English (section 4).
  Keys the app no longer has are simply not used and do no harm.
- The "Translated / all" column of the language list shows how much is left.
- To find what is missing: switch to your language, then click **Export template**. You get a template with your current translations
  filled in, and the texts you have not translated yet have empty values. Translate the empty ones, rename the file to `<code>.json`
  and install it again (`lang.for` is already set to the version that wrote the template).

## 7. Sharing a pack

- **You only need to share the single JSON file.** Users install it with **Install language pack…**. You do not need to modify or
  redistribute the app.
- The app never downloads language packs from the internet by itself. Tell users where to get the file (your own page, for example).
- If you want your pack bundled with the official app, open a pull request in the official repository
  (https://github.com/Oz-Co-two/AutoNotePlotter ). The rules (which files to change, the automatic check, at least 80% translated for a
  new language, the list of translators TRANSLATORS.md) are in [CONTRIBUTING.md](../CONTRIBUTING.md#english).
- If you modify and distribute the app itself, please read the naming rules in [ADDITIONAL_TERMS.md](../ADDITIONAL_TERMS.md).

## 8. Name aliases for people who cannot type Japanese

Some of how the map is made is controlled by words you write in NLM clip and marker names. So that you can use these without typing
Japanese, there are aliases made of ASCII letters. On a screen in any language, the app reads both the Japanese words and the aliases.
Aliases are matched regardless of upper/lower case and full-width/half-width characters.

| What it does | Where to write it | Japanese word | Alias |
|---|---|---|---|
| Keep a generated clip when regenerating | Clip name | contains 「固定」 | `#keep` |
| Regenerate only from this marker's beat onward | Marker name | contains 「ここから」 | `#fromhere`, `#from-here` |
| From this marker to the next one, hit drums and instruments instead of vocals | Marker name | 「ドラム」 as a separate word | `#drums`, `#drum` |
| End a 「ドラム」 range here and go back to vocals | Marker name | 「歌」 as a separate word | `#vocals`, `#vocal` |
| A comment for people (does not split sections) | Marker name | starts with 「※」 | starts with `//` |
| Marks a clip made by the app | Start of the clip name | 「自動」 | `Auto` |
| A chorus section | Marker (section) name | contains 「サビ」 | the word `Chorus` (not `Pre-chorus`) |

- Tags such as `#keep` can be anywhere in the name. They are not recognized when letters or digits continue right before or after them
  (`#keeper`, `#drumroll` and so on).
- 「ドラム」 and 「歌」 count as marks only when the name is just that word, or when it is a separate word set off by spaces or symbols
  (e.g. 「サビ ドラム」, 「サビ（ドラム）」). When it is part of another word, as in 「ドラムソロ」 ("drum solo"), it is not a mark and the
  whole name stays the section name.
- When you work with a screen language other than Japanese, the names the app writes are in ASCII too: generated clip names start
  with `Auto`, the option in the Alternatives window that keeps a section adds `#keep` to the clip name, and section names written
  when importing a song are in English (Intro, Verse, Pre-chorus, Chorus, Interlude, Bridge, Outro, the same as NLM's English screen).

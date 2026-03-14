from googletrans import Translator, LANGUAGES
import asyncio
import time
import re


def CodeLang(lang):
    lang = lang.lower().strip()

    if lang in LANGUAGES:
        return LANGUAGES[lang]

    for code, name in LANGUAGES.items():
        if name.lower() == lang:
            return code

    return "Невідома мова"


async def TransLate(text, lang):
    try:
        lang = lang.lower().strip()

        if lang not in LANGUAGES:
            for code, name in LANGUAGES.items():
                if name.lower() == lang:
                    lang = code
                    break

        if lang not in LANGUAGES:
            return "Помилка: невідома мова"

        translator = Translator()
        result = await translator.translate(text, dest=lang)
        return result.text

    except Exception as e:
        return f"Помилка перекладу: {e}"


async def LangDetect(txt):
    try:
        translator = Translator()
        result = await translator.detect(txt)
        return result.lang, result.confidence
    except Exception:
        return "unknown", 0.0


def read_file(filename):
    try:
        with open(filename, "r", encoding="utf-8") as file:
            return file.read()
    except FileNotFoundError:
        print("Помилка: файл не знайдено")
        return None
    except Exception as e:
        print(f"Помилка читання файлу: {e}")
        return None


def split_sentences(text):
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    return [sentence for sentence in sentences if sentence.strip()]


async def sync_translate(txt_list, lang):
    result_list = []

    for sentence in txt_list:
        translated = await TransLate(sentence, lang)
        result_list.append(translated)

    return result_list


async def async_translate_all(txt_list, lang):
    tasks = []

    for sentence in txt_list:
        tasks.append(TransLate(sentence, lang))

    results = await asyncio.gather(*tasks)
    return results


async def sync_part(text, txt_list, lang):
    detected_lang, confidence = await LangDetect(text)
    translated_list = await sync_translate(txt_list, lang)
    return detected_lang, confidence, translated_list


async def async_part(text, txt_list, lang):
    detect_task = LangDetect(text)
    translate_task = async_translate_all(txt_list, lang)

    detect_result, translate_result = await asyncio.gather(detect_task, translate_task)
    return detect_result, translate_result


def main():
    filename = "Steve_Jobs.txt"
    target_lang = "es"

    print(f"Ім'я файлу: {filename}")

    text = read_file(filename)

    if text is None:
        return

    txt_list = split_sentences(text)

    print(f"Кількість символів в тексті: {len(text)}")
    print(f"Кількість речень в тексті: {len(txt_list)}")

    # синхронна частина
    start_sync = time.time()

    detected_lang, confidence, sync_result_list = asyncio.run(sync_part(text, txt_list, target_lang))
    detected_lang_name = CodeLang(detected_lang)
    target_lang_name = CodeLang(target_lang)
    sync_result_text = " ".join(sync_result_list)

    end_sync = time.time()
    sync_time = end_sync - start_sync

    # асинхронна частина
    start_async = time.time()

    async_detect_result, async_translate_result = asyncio.run(async_part(text, txt_list, target_lang))
    async_lang, async_confidence = async_detect_result
    async_lang_name = CodeLang(async_lang)
    async_result_text = " ".join(async_translate_result)

    end_async = time.time()
    async_time = end_async - start_async

    print("\n ОРИГІНАЛЬНИЙ ТЕКСТ ")
    print(text)

    print("\nМова оригінального тексту:")
    print(f"Назва мови: {detected_lang_name}")
    print(f"Код мови: {detected_lang}")
    print(f"Confidence: {confidence}")

    print("\nМова перекладу:")
    print(f"Назва мови: {target_lang_name}")
    print(f"Код мови: {target_lang}")

    print("\n СИНХРОННИЙ ПЕРЕКЛАД ")
    print(sync_result_text)
    print(f"\nЧас синхронного визначення мови та перекладу: {sync_time:.4f} секунд")

    print("\n АСИНХРОННИЙ ПЕРЕКЛАД ")
    print(async_result_text)
    print(f"\nЧас асинхронного визначення мови та перекладу: {async_time:.4f} секунд")


if __name__ == "__main__":
    main()

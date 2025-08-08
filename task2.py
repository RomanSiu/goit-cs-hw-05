import string
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict

import requests
import matplotlib.pyplot as plt


def get_text(url: str) -> str | None:
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.text
    except requests.RequestException as e:
        return None


def remove_punctuation(text: str) -> str:
    return text.translate(str.maketrans("", "", string.punctuation))


def map_function(word: str) -> tuple:
    return word, 1


def shuffle_function(mapped_values: dict):
    shuffled = defaultdict(list)
    for key, value in mapped_values:
        shuffled[key].append(value)
    return shuffled.items()


def reduce_function(key_values: tuple) -> tuple:
    key, values = key_values
    return key, sum(values)


def map_reduce(text: str) -> dict:
    text = remove_punctuation(text)
    words = text.split()

    with ThreadPoolExecutor() as executor:
        mapped_values = list(executor.map(map_function, words))

    shuffled_values = shuffle_function(mapped_values)

    with ThreadPoolExecutor() as executor:
        reduced_values = list(executor.map(reduce_function, shuffled_values))

    return dict(reduced_values)


def visualize_top_words(words_lst: list):
    plt.style.use('ggplot')
    words = [i[0] for i in words_lst[::-1]]
    plt.barh(words, [i[1] for i in words_lst[::-1]])
    plt.title("Top 10 Most Frequent Words")
    plt.ylabel("Words")
    plt.xlabel("Frequency")
    plt.show()


def main(url: str):
    text = get_text(url)
    if text:
        result = map_reduce(text)

        sorted_result = sorted(result.items(), key=lambda x: x[1], reverse=True)

        visualize_top_words(sorted_result[:10])

        print("Результат підрахунку слів:", sorted_result[:10])
    else:
        print("Помилка: Не вдалося отримати вхідний текст.")


if __name__ == '__main__':
    url = "https://gutenberg.net.au/ebooks09/0900891.txt"
    main(url)

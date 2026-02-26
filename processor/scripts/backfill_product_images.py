import requests


def main():
    # https://m.pricez.co.il/ProductPictures/200x/7290118427681.jpg
    url1 = f"https://m.pricez.co.il/ProductPictures/s/7290010922086.jpg"
    url = f"https://m.pricez.co.il/ProductPictures/200x/7290010922086.jpg"
    resp = requests.get(url1)
    print(resp)


if __name__ == "__main__":
    main()

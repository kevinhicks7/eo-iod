import os
import requests
import datetime
import json
from atproto import Client, Request, models
from datetime import datetime

import urllib.request
import struct


def query_api(cat,params):
    '''
    ncdc_api_key = os.environ.get('NOAA_API') # use reqeusted noaa api token
    if ncdc_api_key is None:
        print('no api key found')
        exit()
    headers = {'token': ncdc_api_key}
    '''
    base_url = 'https://science.nasa.gov/earth/earth-observatory/image-of-the-day/'

    filters = "&".join(f"{param}={val}" for param, val in params.items())
    query_url = base_url + cat + '?' + filters
    response = requests.get(query_url, headers=headers)

    if response == {}:
        return {}
    else:
        return dict(response.json())

def get_image_data():
    url = 'https://assets.science.nasa.gov/dynamicimage/assets/science/esd/eo/images/iotd/2026/cyclone-rains-spur-papua-new-guinea-landslides/papuanewguinea_landslide_oli2_20260420_th.jpg'

    with urllib.request.urlopen(url) as response:
        img_data = response.read()

    i = 0
    while i < len(img_data):
        if img_data[i:i+2] == b'\xff\xc0' or img_data[i:i+2] == b'\xff\xc2':
            height, width = struct.unpack('>HH', img_data[i+5:i+9])
            break
        i += 1

    with open("image.jpg", "wb") as f:
        f.write(img_data)
    return img_data,height,width

def post(text,img,h,w):
    request = Request(timeout=None)  # Disable all timeouts by default.
    client = Client(request=request)
    pw = os.environ.get('EO_IOTD_PW') # from generated app password in bsky
    if pw is None:
        print('no bsky account password found')
        exit()
    client.login('eo-iotd.bsky.social', pw)
    aspect_ratio = models.AppBskyEmbedDefs.AspectRatio(height=h, width=w)
    client.send_image(text=text, image=img, image_alt='alt text',image_aspect_ratio=aspect_ratio)

def main() -> None:
    year, month, day = datetime.now().year, datetime.now().month, datetime.now().day

    text = 'test'
    img,h,w = get_image_data(year)
    post(text,img,h,w)

if __name__ == '__main__':
    main()

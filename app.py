import uuid

import base64

import streamlit.components.v1 as components

import streamlit as st

import plotly.express as px

import plotly.graph\_objects as go

import pandas as pd

import requests

import re

import unicodedata



from io import BytesIO

from datetime import date, datetime

from supabase import create\_client



\# =====================================

\# CONFIGURACIÓN

\# =====================================



LOGO\_CASANOVA = base64.b64decode("/9j/4AAQSkZJRgABAQAAAQABAAD/4gHYSUNDX1BST0ZJTEUAAQEAAAHIAAAAAAQwAABtbnRyUkdCIFhZWiAH4AABAAEAAAAAAABhY3NwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQAA9tYAAQAAAADTLQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAlkZXNjAAAA8AAAACRyWFlaAAABFAAAABRnWFlaAAABKAAAABRiWFlaAAABPAAAABR3dHB0AAABUAAAABRyVFJDAAABZAAAAChnVFJDAAABZAAAAChiVFJDAAABZAAAAChjcHJ0AAABjAAAADxtbHVjAAAAAAAAAAEAAAAMZW5VUwAAAAgAAAAcAHMAUgBHAEJYWVogAAAAAAAAb6IAADj1AAADkFhZWiAAAAAAAABimQAAt4UAABjaWFlaIAAAAAAAACSgAAAPhAAAts9YWVogAAAAAAAA9tYAAQAAAADTLXBhcmEAAAAAAAQAAAACZmYAAPKnAAANWQAAE9AAAApbAAAAAAAAAABtbHVjAAAAAAAAAAEAAAAMZW5VUwAAACAAAAAcAEcAbwBvAGcAbABlACAASQBuAGMALgAgADIAMAAxADb/2wBDAAMCAgICAgMCAgIDAwMDBAYEBAQEBAgGBgUGCQgKCgkICQkKDA8MCgsOCwkJDRENDg8QEBEQCgwSExIQEw8QEBD/2wBDAQMDAwQDBAgEBAgQCwkLEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBD/wAARCACEAXkDASIAAhEBAxEB/8QAHQABAAMBAQADAQAAAAAAAAAAAAcICQYFAQIDBP/EAFwQAAEDAwIDAwUJBw0LDQAAAAEAAgMEBQYHEQgSIQkTMRQiQVFhFRkyV3GBkZXTFhdSVqGz0hgjNzhCQ2JydXaCkpMkVGWDlKWxtNHU4iUzNkZTVVhzdKOywcL/xAAcAQEAAgMBAQEAAAAAAAAAAAAAAgMEBQYBBwj/xAA8EQABAwIEAwUECAUFAQAAAAABAAIDBBEFEiExBhNRIkFxofAUYYGRBxUyQlKxwdEWJTRy4SQzNWKC8f/aAAwDAQACEQMRAD8A1TREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREREXPZxqDhOmtjfkme5Pb7HbWO5O/rJgwOf4hrR4vd0PmtBPTwXQrH3tB9Rr/AJpxHX7Hq+rk9ysU7q226l5jyR7xMfK/bw5nPcdz47Bo9Cz8OovbpuWTYAXKx6mfkMzd60CPHpwogkffWhO3qttZ9kvj9Xrwo/GtD9WVn2SpXjPZkav5TjdpyaizjEYqe70MFfEyR9TztZLG17Q7aIjcBw32Xpe9V60fj7hv9pU/ZLZGiwsGxlPr4LGE9Ufuevmrhfq9eFH41ofqys+yUy4TmuNaiYtb80w65C4Wa6MdJSVIjfGJGhxaTyvAcPOaR1HoWbHvVetH4+4b/aVP2Sv7w8abXbSDRjGNN77W0lZX2OmkhmnpS4xPLppHgt5gD4PA6hYVdBRRMBpnlxv5fIK+CSZ7rSNsFIyrTrlx8aNaI5TPhE9JdsjvdEQ2thtbI+6pH7b8j5HuA5+vVrQdvA7Hopd1v1ModH9KMm1Friw+49C+SnjcektS7zIY/wClI5g+QkrGLSzTjMOInViDE7bVmW736aorausn3cGbB0ssrz7T+Vw9aswugjqQ6af7DfXkoVVQ6Ihke5WuHD3xX6WcR8VZT4bNXUF3t8YlqrVco2x1DYidu8ZyOc17NyBuDuCRuBuN5mWHnD5qDctBdfcfyW5iWjbabobfeYXdC2ne4xVDXD0loLjt+E0LcCKWOaNk0MjXxyNDmuadw4HwIPqVeK0LaKUcv7J2U6ScztObcLxM3zvENN8bqsuzm/0tntFGB3tTUO2G58GtA6ucT4NAJPoCrrVdpTww0874YrpkVS1p2EsVoeGu9o5iD9IChntYshuTJNPMUZUPbQStr7hLED5r5mmJjHEekta5+38YriOHDs+bHrtpBZdTq3U2utE11fVMdRxWxkzY+6qJIhs4yAncM38PSsimoKVtK2pqnEZjpb4+49FVLUSmUxRDZWY98v4Zf76yf6p/4098w4Zf75yf6p/41GfvTeMfHTdPqaP7VPem8Y+Om6fU0f2qly8I/G7z/ZeZqzoPXxVptC+JDTXiHp7xU6dS3J7LG+COr8tpO4O8oeWcvU7/APNu3+ZSmoI4WeFW28MFJkVJbsyqb+MhkppHuno20/c9yJAANnO337z2eCndaipEIlIgN29yzIi8sHM3XAa0646faCYl92GoNylhp5JO4paanjElTVy7b8kTNwCdhuSSGj0kdFAWCdppoVl2S0+P3mzZDjUVZKIobhXxwupmEnYd6Y3l0Y9uxA9JA6qo/aJav/fJ16qcZt1X3lnwmL3KhDXbtdVb81S/5efaP/FBQ3qnopl+klqw27ZNByRZnZWXml2aR3Qc4/rTv4YYYnn1d4B6F0FJg9O6FpnJzu29eC181ZIHnl7Bbrtc17Q9jg5rhuCDuCF8qu/AdqsdU+Hex+W1ZnuuME2Ku5nbvPcgGFx9J3hdH19JDvUVYhc7PE6CR0btwbLYseJGhw71DupvFzw/aQ5G7Es5z6Kmu8QaZqSmpJ6p8AcAR3ndMcGEgg7E77EHbqpDwbPcO1Kxymy3BMhpLzaarcR1NM/cBw8WuB2LHD0tcAR6linq5b7vnHEpmNlp5Wy3G9ZrX0MBlfs3vJK18bAT6Gjdo9gC7Th7141C4PdVq2y5Fba1ls8qFFklim6OBadu9jB6CVo6td4Ob032II38mBsMIMTrvte3XwWvbXHPZ47K2XXgZ5nOM6aYlcc5zGvdRWa0xtlq52wvlLGl4YDysBcfOcB0C/XDcxxvUDGLdmOIXWG42i6wielqIj0c0+II8WuB3BaeoIIPUKJ+N79qrqF/6CH/AFmFaGGLPM2J+lyAfmtg91mFw6LodIeJfRzXW5XC06ZZPLdKq1wNqKpj6Cop+SNzuUHeVjQevoC7nLMvxfBbFU5PmN+orPaqMAzVdXKI427+A3PiSegA6k9As6eyh/ZCzv8Akam/PrzO1I1Avty1asunHlcjLLZrRFXinDvNkqpnyB0jh6SGNY0b+HnfhFbR2FtdXeysPZAvfv2WIKoiDmuGqtpP2g/CfBK+E6kTP5CRzMs1a5p+Q911X098M4T/AIxar6krfslVHSzs0q7U3TjHNQY9XILe3ILdDcBSmzGQwiRu/Lzd8Obb17BdT70zcfjupvqJ326udS4SwlrpHXHr8KiJasi4aPXxVjaHtAOFGvq46RmpjoXSuDQ+e01kcY+Vxi2A9pU82q/Wa+2aDIbHc6a422qh8ogqqSQSxyx7b8zHN3Dh8izF1m7OGt0h0wyHUmXViC5tsNKKk0jbQYjN57W7c/enb4W/gfBd/wBlPqBfao5nppWVck1qoooLtRRvcSKeRzyyUN9Qd5h29bSfSVTVYfTupnVFG8nLvf8A+BSiqJBKI5m2v696vLbtRsNu1dDbqC8skqJ3ckbDE9vMfVuRsulVbtQLNNiGazOot4mOkbW0jh+5BO/T5HAj5lP+OXmHIbHRXmDbaqiDnAfuX+Dm/MQQvjvBPGVbjdfWYRizGsqIHbNBAc29ibEk6G2t9Q4LssbwaGhghq6QkxyDvtod+4D0CvSXiX3NMaxqojpb1c208srO8azkc4lu+2/mg7dQV7L3NY0ve4Na0bknwAVaMluVVnWayyUgL/K6htNSt9TN+Vv+0/KVf9IXGU3CVJD7EwPqJXZWtNyLDc2BBO4A13Kr4ewZmLTP5xLY2C5I8t7+8/BWMtF4t1+oWXK1zmamkJDX8jm77HY9CAfFeTlOfY5iD2Q3SokfUSN5mwQM538vrPUAD5SvSoaWhxiwxUocI6W3U2znH8Frd3OPy7Eqtdxq6/M8pknY0uqLnVBkTSfghx2a35ANh8y1vHnG1fwph1LDE1rq2awtYloIAzEC9z2iA0E/O1lk4FglPitRK95IhZ8z0ubdNSp/xfUTGstmdSW2eWOpa3m7idnI8j0kbEg/MV0yqxE+4YblDXO82qtdVs4DwdynqPkI/IVaGjq4K+kgrqZ/NFURtlY71tcNwrvo341qeKoZ6bEmhtTCbOAFrg3F7G9iCCD3bdVDiTBYsKeySmJMbxpfXXx94Nwv2REX01cyiIiIiIiIiIiIiIiIixS40v20mon8qD8zGtrVi1xv2+rt3FPn8dZA6MzV0VRHuPhRvp4nNcPWCCt/w9/UO8P1C1+I/wC2PFa7aP8A7EmEfzctv+rRrr1UTTrtAeGTHdPsYx+6Zbco622Waio6ljbPUuDZY4GMeAQzY9QeoXQ++M8Kv45XT6lqv0FrpKCqLyRGd+hWS2eKw7Q+as0irL74zwq/jldPqWq/QU34lqhhma6d0+qljuhON1NJNXNq54nQ8sMRcHuc1wBbtyO8fUqJKWaEXkYR4hTbKx+jSCqPdqdq/wD9G9ErVVf4cu7Wu+VlNGf/AHXkH+AV7fZbaPe5WMX7Wq7Um1RepPcm1Oc3qKWJ28z2+x8ga3/En1qk2oOSZJxLa/192t8MktwzK9tpbbA7r3UTniKnjPsbGGAn2ErabTbBrTpngVgwCxsAorFQRUUZA2Mha3zpD/Cc7mcfa4re159goWUo+07f9fPRYFP/AKicynYbLLbtGtIPvda6S5fbaXu7RnERuTC1uzW1jdm1LflLi2Q+2Uq8vAhq599fh7sra6q728Yv/wAhV/M7dxEQHcvPp86Ex9fS5rl+XHrpB99fh/u1TQUve3jEyb5Q8rd3uZG09/GPSd4i47elzGqlnZsau/cJrbJglyquS15vTeSNDjs1tdFu+B3zjvI/aXt9SH+YYZ/2j/T/AB5he/09V7nevzVse0B4a8o11wuzZDgNKK3IcVknIoOYNdV0sobztYSQOdro2kA7bguHjsDQfH8g4ytMrXHhmON1Nx+goHP7u3wUFXEyJznFztm8nTdziflK1l1Q1+0i0XqbfR6m5nBY5roySSkbJTzS961hAcR3bHbbFw8dvFcP+rq4Uvjeov8AIKz7JY9FWVEcAj5Odvdof2U54Y3SZs+UrOT78PHMP+suqnz01V+gvpLrlxu26J9dVZdqXBDTNMskk9NUCNjWjcucXM22AG536LR79XVwpfG9Rf5BWfZLktXuNHhlyTSjM8esuqdJU3C54/cKOkgFDVNMs0lO9rGgmIAbuIHU7LMZWSOcAaXy/wAKkwtAuJfP/K4/gI4w8y1mu9w0u1RqYa69UlEa+3XRkTYn1MTHNbJHK1oDS8czXBwA3HNv1G5str7qjSaM6Q5NqJUOZ31sonCijeektW/zIGe0GRzd/YCs0+zSpKmo4m6aeGJzo6ayV8kzgOjWkNaCf6Tmj51Kvam6v+U3HHNErVVeZSN927s1rvGRwLKeM/I3vHkfw2FUVNAx+JCGMWabE/r696siqHNpi9x12VXOGrS+v1/17seM3Qy1dPV1jrpfJnEkupo3d5MXH1vOzN/wpAtHu0C0bj1K4fqy6WmhabrhLvdejbGzqaZreWojG3gO78/YemJqjzsvdHvuewC8axXSl5a3KJTQW5zm9W0MLvPcPY+YEf4lpV26mmp6ynlpKuFk0E7HRyxvG7XscNi0j0gg7KGJ15Fa0s2j9H9l7S04MBDvvegsquzS1c+4jWio09uVV3dtzem7iMOds1tdCHPhP9JplZ7S5q1aWIGteDXvhs4hLpZLPLJTSY7dY7lZag77mAuE1M7f07DlB9rXBbK6V5/bNU9Ocd1CtBAp77QRVfIDv3UhG0kZ9rHhzT7WpjkLXOZVM2cPXl+SULyAYnbhY+SN5+NKRnr1PcP86laAcb3CBSa52B+eYPRxQ53aIDytaA0XaBo37h5/7QfuHH+KehBbQSJvPxtBvr1RI/zqtqFfitQ+mkhkjOoH7KFJG2Vr2u6rIPg94rb7w2ZjLh2aNrH4bcKrurnRSNd3tsqAeUzsYeoI22ez0gfhAK//ABj3a2X7hDze9WWvgrqCutVPUU1TA8PjljdUQlrmuHQgg7qFuPjg1+7OlrNbdLbUPd+ljMt9ttOzrcImjrURtHjM0DzgPhgb/CHnU5wXibyXHdC8y0ByDv7lYL7RgWol277bUiZkjgN/3p/K7dvocdx4u3t5MeJOZWQaOBGYfH14j3qHMdTB0Mm1jYqfuyh/ZCzv+Rqb8+uF7TP9sw7+b9D/AKZV3XZQg/fCzs/4Gpvz5XHdp5bayk4jaWungc2CuxyjfBJt5rw2SZjgD6wR4e0etWs/5d39v6BQP9GPFaE8Kf7W3Tb+blF+bClZU14f+NrhtwfRPCcQyXPn0t1tFlpqSsgFsqn93KxgDm8zYyDsfSCQpA98D4UfjKk+qKz7Jc/PR1JlcRGdz3HqtjHNGGAFw26r3uNP9q3qJ/Jbfz0ap12UX7JGcfyHB+fClfic4z+HTUTQXMsKxHO31t4u1AIaSnNtqo+8f3rHbcz4w0dAfEqMuyftla/Nc+vDYHeSQ2ukpnS7dO8fK5zW7+vaNxWygifDhkwkBGvfp0WLI9r6phab+irwa2497o49Fe4I95ra/wA/YdTE7ofoPKfpXk6E5FzMrMYqJOrf7qpwT6OgeB+Q/OVK1dRwXCjnoKpnPDURuikb62uGxVaaCprMCzRr38xfbKoxyAdOePfZ30tP5V+Z+Ob8HcW0fE8ekUvYl+FgSf8AzYj3sX03A/5xhM2GO+0ztN/P8/zUz6t5H7hYnNTwyctTcj5NHseoafhn+r0/pBcHofjvl16nyCePeK3t5IiR0Mrht+Ru/wDWC8jVbKI8lyYsophLR0TBDCWncOcernD5T0/ohTPgGPDGcWo7e9gbO9vf1Hr7x3Uj5hsPmVdC4cd8fuqwc1NRCzehcDofi+7ge8MClODgWACI6Sz79bHfysPErntaci9y8abaIZNp7o/kOx6iJuxd9J5R85XIaH475dep8gnj3it7eSIkdDK4f/Td/pC8HU/ITkeXVLoXl9PRnySDbqCGnqR8rt/m2U3YBjwxnFqO3vYBO9vfVH/mO6kfN0HzKjCx/Hf0gSV51p6PRvQlpIb835nj3BTqv5Fw+2AaSTb/AB3+QsPioz1yx3yS602RwR7R1re5mIH760dD87f/AIrqtFMh908afZ5pN5rY/lbuepiduW/QeYfMF0udY83JsXrbY1oM3J3sHslb1b9Ph86g7S+/nHcwpjM4sgrD5JOD025iNifkcB+VSxYfwN9IEWIjSnrNHdLuIDvk7K8+JXlIfrzh99OdZIdR4DbyuPgrIIiL9ALgEREREREREREREREREVeuKLg1wjiTFNe5LnLj+U0MPk8N0hhErZodyRHNHuOcAk7EEEbnxHRWFRWwzSU7xJGbEKL2NkblcNFmseyfznc8ur1iI9G9umH/AOl8e9P518bth+rpv0lpUi2P11W/i8gsb2GHp5rNX3p/OvjdsP1dN+krTO4b8zpeEmm4b7LnVDRXHyR1vqrv5K90bqd9Q6WRrWcwI5mu5DufAuVhEVE2J1M+XmG9jcaDdTZSxR3yjfRUz4ZOz5foZqlS6k5PnFDkLrbTTNoKeChdD3VRIOTvSXOO+zC8AbeLgfQrmIix6iplqn55TcqyOJsQysC+ksUc8T4ZmNfHI0tc1w3DgehBCz/rezByS257Ll+B6u2+zwUt1NxtET7bI+SjDZe8haXB4DizZo3267LQNFKmrJqS/KNr7968khZNbONlVzi64QMk4m67FLjSZtbbJNYKOeCobLRyStmfKYySzZwIALD0O/iFXo9k9m3o1gsn1ZN+mtKEWRDilVTsEcbrAe4Kt9JFI7M4arNU9k/nPo1dsX1dN+kvlnZP5yXtEmr1iazfzi23TEgewcw3+laUorPrqt/F5BR9hg6eagzhg4TcK4Z7XWvtdwmvWQXZrWV91njEZMbTuIomAnu2b9T1JcQCT0AFftW+zj1B1c1MyHUe9ax2pk99rn1Ai9y5XdzD0bFED3nUMjaxo/iq+iLHjxCojkMwd2judFY6njc0MI0C8TCMRtGA4fZsKsMPd2+yUUNDTjbqWxtDeY+07bn2kr20RYZJcblXAWFgqv8AF7wXM4l73Ycos2U0uP3a100lDVSz0jphUwc3PG3zXDYsc6T+v7F23CloZlnD1p5U6e5FmVJkVKyvfV2+SCmfCadkgHPGQ5x3HOC4e17lNSLJdWTOhFO49ket1WIWB/MA1VGKbs6soi17GsUmpdq8lbl33SeQigkMhj8s8o7rm5tubbzd9tt1edEUaiqlqrc03toF7HEyK+XvRUp4huzcx/UzLqjNtMcmpcVqbk8y19unpTJSPlPwpYuQgxlx6luxG+5G3grrIlPVS0rs8RsUkiZMLPCr5wj8Jdu4Y7Rd5KjIvd2/X50Qq6pkHcxRRR83JHG0knxe4lxPXp0G3XpOJDhmwbiTxens+SyzW66W1zpLZdqZodLTOdtzNLT0fG7Ybt3HgCCCpfRHVczpueXdrqghYGcu2izYm7J7NBK4U+sFkdHueUvtkrXEe0B52+lfT3p/OvjdsP1dN+ktKkWb9dVv4vIKj2GDp5rN2g7J3K3VcQuesVpjpeYd46C1yPk5fTyhzwN/lKu/oZoZhHD/AIPFhOE08roy81FbW1BBnrZyADJIQAPAABo6AAD1kyGix6nEKirblldp8lZFTxwm7BqijfUbSuXKa4Xuy1EMNY5obPHLuGybdA4EA7Hbp4egKSEXMY/w/QcS0RoMRZmYSDvYgjYg9x/QkHRbSgxCfDZhPTmztvEdCogw3RavortDcslqKYw0zxIynhcXF7h1HMSAAN/l3UqXaKvntlVBa5I46uSJzIXyE8rHEbAnb1eK/rVM77xq8RVrvVwttHwaZRWU9JVSwRVLfLOWZjXkNeNqUjYgA9CfFVcM8EUGBUclDhTS0O+0S7tG4te5tsNraDfcqWJ43PXTNnqjcjYW0+X5qbcc0UudvvtHcbxcKKemp5RK+OMuLnkdQOo223239il9Vl0K4odZdUtRKXD804ab7hlsnp55X3ar8p7uNzGczWHvKdjfOPT4X0qzSlgXB2H8GxvpaBmUPOY3dmJ0sNddunvPVeV2MVGMuEs7r20GlvJFEOTaK3O5X+suVnuFHBTVMvesjkLg5rj1d4Ajbm32UvIquI+FsM4qgZT4kwuDDcWJBBtbcdx6eHRTw7FKnCnmSmNiRY6XX8trjrobbTQ3OSOSrjia2Z8ZPK54GxI39fiv6kRb6KMRRtjBJsANdTp1PVYD3Z3F3VERFYooiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiKJstumaVuoz8Xx7IPIWyQsfG2QgMBEfMevKT12K/b7ldYfx4pP7V32a6HNcAx3LKuOsrK91FWxNDDJG9oLm+IDgfl6Fc395ewejL6n6Wf7V8QxLh7G24jUvMckzHyOcwtrDEA06huQg2Ldfd0Xb02IURp4mhzWENAIMOe5Hff3rp8Ksuc2yrqJcqv8NwgfGGxNY8u5Xb+PVo9C4+C8ai59ebr9zV6ht1LbphE2Jx5fNJcGncNJJ807/kX64NHU4tqPVYhR3Watt7qfvDzu3HNyNdzDboD1IX30angprjlDaiaOImpj2D3Bu+zpd/FVwVX1ocOwfmSwxmWoZKOcXOzRszAc0WLm3Ond3dwUnxey+0VmVj3ZIyzsACzjb7PcbL5mxnWWnifUPzGnLYml5/XSegG/wCAuo0xyqtyzG/LLkGmqp5nQSPaNhJsAQ7YeB2P5F7txuFAbfVAVtOSYX/vjfwT7VH2jdxorPgt2u9zqGU9HRTzVM8zzs2ONkTXOcT6gASujoqEYBxNSUdFUSPjmjlLg+QyC7cmUi5NjqdlrZp/rDDJZpo2tcxzbFrQ3e99t1Xjj54gdRLBlGJ6C6MX2st2R398c1bNb5OSp2lk7umgZIOsfM7mc4jY7BvXYnf79n/r/qFlN9y7Q/WK+1dxyPHHOnpJq+TnquSOTuqiF7z1fyPLCCdzs53XYDaPeD+11vEtxa5jxI5DTPfa7FM6W3MlHRs0gMVJH6v1uBjifU7kPpX24pKOo4XuMvEuIO0QPisWTyiW5tjHQvAENazb0l0T2SD1vJPoX3TkxZPq/KM+W9+/Nvb5Lhc77+0X7N7fBT5x+a159olpFbLtpzdG2y6Xe8x0DqzuWSvih7qSR3IHgt3JY0bkHYb7deq4nhG4xMpvuTO0O4iz5BmW7XWu4VELKcV4e0ObE8NAYJC0hzHNG0gIHjtzfydqXU09ZofiFZSTMmgnyKOSKRh3a9jqWYhwPpBB3XWcRXChR68aR41k+Ihlv1Ax6y0j7ZVtd3Zq2Nia7yeRw8Dv1Y/9y72ErGhbT+yMbMLZie13gi1vh1VrzJznFh2tp1XZccGo2a6V6AXLMMAvslovEFwooY6qOKOQtY+UBw2ka5vUexRfrnxP6jaY8HWnGcWa4Mly/Nbfb4prrNCxxhe+k72aYR7cnOSNgOXlHMTt0AVfNTeKu46m8K2QaNasMmodRcauNDDJ5THyPuEcU4a8uHonZts8en4Q/dAdFxfNceB/QB4aeUUtuBO3QE23p/oP0K+ChEXLjmaL5z8Ra48Qq5Jy7M5h+7+q7S16MdpDebZSXim4grW2GugjqYw64PBDXtDhuBTbA7Fc3mufcavCLe8Xy3VzU63ZXYrvcPJJrayXvxLG0B0g3dCwxu5T5rmnx8QR0V4MI1G09iwuwRS53jrHstdK1zXXSAFpETdwRzdCqgdp/k+NZHiGAU+PZDbLpLHeKgvZRVcc7mgxNAJDCdtyoUs7qioEMkbcpv8Adt3KUsYjjztcb+K67jS1r1rtesOB6CaMZLDjtZlMMU0le5jeaSWad8UbC8scWMb3ZJLRueb2bLnvvDdpL/4h7R9Yv/3ZTPxS8NOl2vFXZrjkuenEMls8JZSV8VREHugLt+V0b3NLgHcxa4EEEu8VA/vf2Jj4PGDVj54v95XlPNAIGtBDSN7szXPikjJC8nUj+6yl/h30t4xsR1Ebd9b9W6DIsZFFPEaKGsdI7vzy92/Yws8Nnen0q0Szc0oocm4cuNPEtJcZ1euGY4/kVIDcO8m3gk7yOcgcgke0OY6Jrg4EHxHgTvpGsHEWFsjXXBBFxYW8lfTOBaR0PeboiIteslERERERERERERERERERERERERERERERERERERERERERERERERERERERERcVk+lVjyq7yXmur66KaVrWlsTmBuzRsPFpK8n7w+Mf97XT+tH+gpLRcjV8BcN1076mopGue8kkm9yTqTutvFj2JQMEUcxDQLAabLl8Q08sGGyS1NvM89TM3kdNO4FwbvvyjYAAdAvNv+j2L365S3QzVlJLO4vlbA5vI5x8XbOadifSu6RZcvCGBTULMNfSsMLDcNtse8jvue83171S3F65k5qWynOdCb9yjQaD4xuN7tdCP40f6C9HNNI7Hl+l110ohulxs1tvFOaWpqaF7PKTG5wMg5ntcPPALT0+CSBsu6RWYNwtg3D85qcMp2xvOlwNbb2ubrysxSsxBnLqZC5vRRxoLoTh/Dzg33CYbPW1VPJVy1tRV1rmOnnlfsN3FjWt6Na1oAHg317r8tf9AcM4isLhwvMqiupIqWtZXU1XQuY2eGRoc07F7XDZzXEEber0gKTEXSc+Tmc6/a3utZy25cltFBGoXCJhupmj2KaM5LmOSut2IvjdSVzJIPK5WxxvjY2QmMtIDH7dGg+aPapstVuhtFro7TTve6Kip46djn7cxaxoaCdvTsF/WiPmfI0NcdNT89161jWm4Crzr1wPaPa+5TDml8mu1jvHK2OsqLS+JnlrG9GmVr2OBeANg8bHbod9ht3ma8PWmWe6R0Wit/tUzsdtlLTUtAYpeWopO4ZyRSRyEHZ4b03IIO5BBBIUlIp+1TENbmPZ29yjymXJtvuqVnsqtEdztn2cAej9fpPsF02nHZu6EafZbQZfNdMkyGa2TNqKekuc8Bpu9ad2ve2OJpfsQCATt6wVa5Fc7EqtwLTIVAUsINw1V84heC7TziPy6hzLLsmyK3VdBbm22OK2yQNjdG2R8gce8jcebeQjx22A6KLfeqtEvx/zj+2pPsFdVFGPEKqJoYx5AC9dTxPOZzdVXXQngX0c0Fy5udWOrvl6vcEb46Se6zxObSh7S1zo2RxsHMWkt3O/QnbbdWKRFRNPJUOzym5U2MbGLNFkREVSmiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIiIv/Z")



st.set\_page\_config(

&#x20;   page\_title="Casanova CheckList",

&#x20;   page\_icon="🚗",

&#x20;   layout="wide"

)



API\_URL = "http://186.96.185.112:4000/api/logUnits/flotaVehicular/download"



COLUMNAS = \[

&#x20;   "Linea",

&#x20;   "Version",

&#x20;   "Modelo",

&#x20;   "Serie",

&#x20;   "Placa",

&#x20;   "Fecha Compra",

&#x20;   "Unidad de Negocio",

&#x20;   "Nombre Cliente",

&#x20;   "Almacen"

]



ESTADOS\_PERMITIDOS = \[

&#x20;   "Confirmación de servicio",

&#x20;   "Orden de Servicio Cerrada por el Cliente",

&#x20;   "Solicitud en Aprobación",

&#x20;   "Carga de documentos",

&#x20;   "Validación de documentos",

&#x20;   "Orden de Servicio Finalizada",

&#x20;   "Orden de Servicio en Proceso"

]



\# =====================================

\# ESTILOS

\# =====================================



st.markdown("""

<style>

.stApp {

&#x20;   font-family: "Montserrat", "Century Gothic", Arial, sans-serif;

&#x20;   background-color: #F7F9FC;

&#x20;   color: #111111;

}

h1, h2, h3, h4, label {

&#x20;   font-family: "Montserrat", "Century Gothic", Arial, sans-serif;

&#x20;   color: #111111 !important;

}

div\[data-testid="stMetric"] {

&#x20;   background: white;

&#x20;   border: 1px solid #D2DCEB;

&#x20;   padding: 8px 12px;

&#x20;   border-radius: 10px;

}

div\[data-testid="stMetricValue"] {

&#x20;   font-weight: 700;

&#x20;   font-size: 1.35rem;

&#x20;   color: #111111;

}

div.stButton > button,

div.stDownloadButton > button,

button\[kind="primary"] {

&#x20;   background-color: #004876 !important;

&#x20;   color: white !important;

&#x20;   border-radius: 8px;

}

\[data-testid="stSidebar"] { background-color: #F7F9FC; }

\[data-testid="stMetric"] { border-top: 4px solid #FFB700 !important; }

\[data-testid="stToolbar"], #MainMenu, \[data-testid="stDecoration"], footer, \[data-testid="stSidebarCollapsedControl"] {display:none !important;}

.stButton button p {font-size: 16px !important; font-weight: 700 !important;}

.stButton button\[kind="primary"] {background:#FFB700 !important;color:#213769 !important;}

.block-container {padding-top:2rem;}

\[data-testid="stMetricValue"] {font-size: 30px !important;}

\[data-testid="stCaptionContainer"], \[data-testid="stCaptionContainer"] p,

\[data-testid="stMetricLabel"], \[data-testid="stMetricLabel"] p,

\[data-testid="stMetricValue"], \[data-testid="stWidgetLabel"] p,

\[data-testid="stMarkdownContainer"] p, \[data-testid="stRadio"] label,

\[data-baseweb="select"] \*, \[data-baseweb="input"] input,

\[data-baseweb="textarea"] textarea, \[data-testid="stDateInput"] input {

&#x20;   color: #111111 !important;

}

\[data-baseweb="input"] input::placeholder, textarea::placeholder {color:#555555 !important; opacity:1;}

\[data-testid="stButton"] button p, \[data-testid="stDownloadButton"] button p {color:white !important;}

\[data-testid="stButton"] button\[kind="primary"] p {color:#111111 !important;}

</style>

""", unsafe\_allow\_html=True)



\# =====================================

\# SUPABASE

\# =====================================



try:

&#x20;   if "supabase" not in st.session\_state:

&#x20;       st.session\_state.supabase = create\_client(

&#x20;           st.secrets\["SUPABASE\_URL"],

&#x20;           st.secrets\["SUPABASE\_KEY"]

&#x20;       )



&#x20;   db = st.session\_state.supabase



except Exception:

&#x20;   st.error("No fue posible configurar Supabase. Revisa Secrets.")

&#x20;   st.stop()



\# =====================================

\# FUNCIONES

\# =====================================



def cliente\_privado():

&#x20;   return create\_client(st.secrets\["SUPABASE\_URL"], st.secrets\["SUPABASE\_SERVICE\_KEY"])





def administrador\_privado():

&#x20;   identidad = db.auth.get\_user().user

&#x20;   if not identidad or identidad.id != st.session\_state.get("usuario\_id"):

&#x20;       raise PermissionError("Sesión inválida")

&#x20;   privado = cliente\_privado()

&#x20;   filas = privado.table("perfiles").select("rol,activo").eq("id", identidad.id).execute().data

&#x20;   if not filas or not filas\[0]\["activo"] or filas\[0]\["rol"] != "maestro":

&#x20;       raise PermissionError("Acceso denegado")

&#x20;   return privado





def normalizar\_serie(valor):

&#x20;   if pd.isna(valor):

&#x20;       return ""

&#x20;   return re.sub(r"\[^A-Z0-9]", "", str(valor).upper())





def normalizar\_texto(valor):

&#x20;   texto = str(valor).strip().lower()

&#x20;   texto = unicodedata.normalize("NFKD", texto)

&#x20;   texto = "".join(

&#x20;       c for c in texto

&#x20;       if not unicodedata.combining(c)

&#x20;   )

&#x20;   return " ".join(texto.split())





def interpretar\_fecha(valor):

&#x20;   if pd.isna(valor) or not str(valor).strip():

&#x20;       return None

&#x20;   texto = str(valor).strip()

&#x20;   # Excel puede entregar fechas como objetos o texto ISO.

&#x20;   if re.match(r"^\\d{4}-\\d{2}-\\d{2}", texto):

&#x20;       fecha = pd.to\_datetime(texto, errors="coerce", yearfirst=True)

&#x20;   else:

&#x20;       fecha = pd.to\_datetime(texto, errors="coerce", dayfirst=True)

&#x20;   if pd.isna(fecha):

&#x20;       return None

&#x20;   if fecha.tzinfo is not None:

&#x20;       fecha = fecha.tz\_convert("America/Mexico\_City").tz\_localize(None)

&#x20;   return fecha.isoformat()





def mostrar(valor):

&#x20;   if pd.isna(valor):

&#x20;       return "Sin información"



&#x20;   if isinstance(valor, (date, datetime)):

&#x20;       return valor.strftime("%d/%m/%Y")



&#x20;   texto = str(valor).strip()



&#x20;   if texto.lower() in ("", "nan", "none"):

&#x20;       return "Sin información"



&#x20;   return texto





def consultar\_tabla(tabla):

&#x20;   registros = \[]

&#x20;   inicio = 0

&#x20;   limite = 500



&#x20;   while True:

&#x20;       respuesta = (

&#x20;           db.table(tabla)

&#x20;           .select("\*")

&#x20;           .order("id")

&#x20;           .range(inicio, inicio + limite - 1)

&#x20;           .execute()

&#x20;       )



&#x20;       bloque = respuesta.data or \[]

&#x20;       registros.extend(bloque)



&#x20;       if len(bloque) < limite:

&#x20;           break



&#x20;       inicio += limite



&#x20;   return registros





@st.cache\_data(show\_spinner="Descargando base maestra...")

def cargar\_base():



&#x20;   respuesta = requests.get(API\_URL, timeout=90)

&#x20;   respuesta.raise\_for\_status()



&#x20;   archivo = BytesIO(respuesta.content)



&#x20;   try:

&#x20;       df = pd.read\_excel(archivo)

&#x20;   except Exception:

&#x20;       archivo.seek(0)

&#x20;       df = pd.read\_csv(archivo)



&#x20;   df.columns = df.columns.astype(str).str.strip()



&#x20;   faltantes = \[

&#x20;       c for c in COLUMNAS

&#x20;       if c not in df.columns

&#x20;   ]



&#x20;   if faltantes:

&#x20;       raise ValueError(

&#x20;           "Columnas faltantes: " + ", ".join(faltantes)

&#x20;       )



&#x20;   for campo in \["Marca", "Estatus", "Subestatus"]:

&#x20;       coincidencia = next((c for c in df.columns if normalizar\_texto(c) == normalizar\_texto(campo)), None)

&#x20;       df\[campo] = df\[coincidencia] if coincidencia else "Sin información"

&#x20;   df = df\[COLUMNAS + \["Marca", "Estatus", "Subestatus"]].copy()



&#x20;   df\["Serie"] = df\["Serie"].apply(normalizar\_serie)



&#x20;   df\["Nombre Cliente"] = (

&#x20;       df\["Nombre Cliente"]

&#x20;       .fillna("")

&#x20;       .astype(str)

&#x20;       .str.strip()

&#x20;   )



&#x20;   df.loc\[

&#x20;       df\["Nombre Cliente"].str.upper().isin(\[

&#x20;           "",

&#x20;           "SIN INFORMACION",

&#x20;           "SIN INFORMACIÓN",

&#x20;           "NAN",

&#x20;           "NONE"

&#x20;       ]),

&#x20;       "Nombre Cliente"

&#x20;   ] = "SIN CONTRATO"



&#x20;   df.attrs\["actualizada"] = datetime.now().astimezone().isoformat()

&#x20;   return df





def folios\_serie(serie):

&#x20;   filas = \[]

&#x20;   for inicio in range(0, 1000000, 500):

&#x20;       bloque = db.table("atenciones\_vehiculo").select("\*").eq("serie", serie).order("id").range(inicio, inicio+499).execute().data or \[]

&#x20;       filas.extend(bloque)

&#x20;       if len(bloque) < 500:

&#x20;           break

&#x20;   return filas





def fecha\_asig(valor):

&#x20;   if valor is None or pd.isna(valor) or valor == "":

&#x20;       return "Sin registro"

&#x20;   f = pd.Timestamp(valor)

&#x20;   if f.tzinfo is not None:

&#x20;       f = f.tz\_convert("America/Mexico\_City")

&#x20;   return f.strftime("%d/%m/%Y %H:%M")





def dias\_asig(f):

&#x20;   inicio = f.get("fecha\_creacion") or f.get("fecha\_registro")

&#x20;   fin = f.get("fecha\_conclusion") if f.get("situacion") == "Concluido" else pd.Timestamp.now(tz="America/Mexico\_City")

&#x20;   if not inicio or fin is None:

&#x20;       return None

&#x20;   def local(v):

&#x20;       t = pd.Timestamp(v)

&#x20;       return t.tz\_convert("America/Mexico\_City") if t.tzinfo else t.tz\_localize("America/Mexico\_City")

&#x20;   return max(0, (local(fin).date()-local(inicio).date()).days)





def tabla\_asig(filas, nombres):

&#x20;   return pd.DataFrame(\[{"Folio": f\["folio"], "Situación": f.get("situacion"),

&#x20;       "Trámites": ", ".join(f.get("tramites") or \[]), "Conceptos Excel": f.get("conceptos"),

&#x20;       "Fecha de creación": fecha\_asig(f.get("fecha\_creacion") or (f.get("fecha\_registro") if f.get("origen")=="Manual" else None)), "Días abiertos": dias\_asig(f), "Origen": f.get("origen"), "Registrado por": nombres.get(f.get("registrado\_por"), "Sin registro / no visible"),

&#x20;       "Registro": fecha\_asig(f.get("fecha\_registro")), "Conclusión": fecha\_asig(f.get("fecha\_conclusion")),

&#x20;       "Concluido por": nombres.get(f.get("concluido\_por"), "Sin registro / no visible"),

&#x20;       "Estado Excel": f.get("estado\_atencion"), "Observaciones": f.get("observaciones")} for f in filas]).fillna("—").replace("", "—")





def panel\_asig(serie, editable, prefijo):

&#x20;   filas = folios\_serie(serie)

&#x20;   nombres = {p\["id"]: p\["nombre"] for p in db.rpc("responsables\_asig", {"p\_serie": serie}).execute().data}

&#x20;   a,b = st.columns(2)

&#x20;   a.metric("ASIG abiertos", sum(f.get("situacion")=="Abierto" for f in filas))

&#x20;   b.metric("ASIG concluidos", sum(f.get("situacion")=="Concluido" for f in filas))

&#x20;   if filas:

&#x20;       st.dataframe(tabla\_asig(filas,nombres), hide\_index=True, use\_container\_width=True)

&#x20;   if not editable:

&#x20;       return

&#x20;   reqs = db.table("checklist\_requisitos").select("requisito").eq("activo",True).order("orden").execute().data or \[]

&#x20;   opciones = list(dict.fromkeys(r\["requisito"] for r in reqs))

&#x20;   with st.expander("+ Agregar ASIG"):

&#x20;       alta\_key = prefijo+"\_alta\_"+serie

&#x20;       with st.form(alta\_key+str(st.session\_state.get(alta\_key+"\_version", 0))):

&#x20;           folio = st.text\_input("Folio ASIG").strip().upper()

&#x20;           tramites = st.multiselect("Trámites solicitados", opciones)

&#x20;           otro = st.text\_input("Otro trámite (opcional)").strip()

&#x20;           situacion = st.radio("Situación", \["Abierto","Concluido"], horizontal=True)

&#x20;           obs = st.text\_area("Observaciones (opcional)")

&#x20;           guardar = st.form\_submit\_button("Guardar ASIG")

&#x20;       if guardar:

&#x20;           if not re.fullmatch(r"ASIG\[A-Z0-9]+",folio) or not (tramites or otro):

&#x20;               st.warning("Indica un folio ASIG válido y al menos un trámite.")

&#x20;           elif any(f\["folio"]==folio for f in filas):

&#x20;               st.warning("El folio ya existe para esta unidad. Utiliza la opción de seguimiento.")

&#x20;           else:

&#x20;               db.table("atenciones\_vehiculo").insert({"serie":serie,"folio":folio,"origen":"Manual","fecha\_creacion":pd.Timestamp.now(tz="America/Mexico\_City").tz\_localize(None).isoformat(),"estado\_atencion":"Registro manual","situacion":situacion,"tramites":tramites+(\[otro] if otro else \[]),"observaciones":obs}).execute()

&#x20;               st.session\_state\[alta\_key+"\_version"] = st.session\_state.get(alta\_key+"\_version", 0)+1

&#x20;               st.rerun()

&#x20;   if filas:

&#x20;       with st.expander("Seguimiento e historial ASIG"):

&#x20;           elegido = st.selectbox("Folio", filas, format\_func=lambda f: f\["folio"], key=prefijo+"\_folio\_"+serie)

&#x20;           with st.form(prefijo+"\_seguimiento\_"+serie+str(elegido\["id"])):

&#x20;               actuales = elegido.get("tramites") or \[]

&#x20;               adicionales = st.multiselect("Agregar trámites", \[x for x in opciones if x not in actuales])

&#x20;               otro = st.text\_input("Otro trámite adicional").strip()

&#x20;               situacion = st.radio("Situación", \["Abierto","Concluido"], index=int(elegido.get("situacion")=="Concluido"), horizontal=True)

&#x20;               guardar = st.form\_submit\_button("Guardar seguimiento")

&#x20;           if guardar:

&#x20;               db.table("atenciones\_vehiculo").update({"situacion":situacion,"tramites":list(dict.fromkeys(actuales+adicionales+(\[otro] if otro else \[])))}).eq("id",elegido\["id"]).execute()

&#x20;               st.rerun()

&#x20;           eventos = db.table("historial\_asig").select("folio,movimiento,nombre\_usuario,fecha\_movimiento").eq("asig\_id",elegido\["id"]).order("id",desc=True).limit(100).execute().data or \[]

&#x20;           if eventos:

&#x20;               st.dataframe(pd.DataFrame(eventos).assign(movimiento=lambda d: d.apply(lambda r: str(r\["movimiento"]).replace("ASIG", r\["folio"], 1) if str(r\["movimiento"]).startswith("ASIG") else r\["folio"]+" · "+r\["movimiento"], axis=1)).drop(columns=\["folio"]).assign(fecha\_movimiento=lambda d: d\["fecha\_movimiento"].map(fecha\_asig)).rename(columns={"movimiento":"Movimiento","nombre\_usuario":"Responsable","fecha\_movimiento":"Fecha y hora"}).fillna("—"),hide\_index=True,use\_container\_width=True)





def permite\_no\_aplica(requisito):

&#x20;   nombre = normalizar\_texto(requisito)

&#x20;   return nombre in {"permiso antra estampa", "permiso antra documento", "permisos antra", "permiso antra"}







def asegurar\_requisito\_engomado():

&#x20;   """

&#x20;   Crea PRESENTA ENGOMADO una sola vez en checklist\_requisitos.

&#x20;   Se coloca inmediatamente después del requisito de placa que tenga

&#x20;   el mayor orden entre PLACA TRASERA y PLACA DELANTERA.

&#x20;   """

&#x20;   privado = cliente\_privado()

&#x20;   existentes = (

&#x20;       privado.table("checklist\_requisitos")

&#x20;       .select("\*")

&#x20;       .execute()

&#x20;       .data

&#x20;       or \[]

&#x20;   )



&#x20;   nombre\_nuevo = "PRESENTA ENGOMADO"

&#x20;   if any(

&#x20;       normalizar\_texto(r.get("requisito", "")) == normalizar\_texto(nombre\_nuevo)

&#x20;       for r in existentes

&#x20;   ):

&#x20;       return



&#x20;   placas = \[

&#x20;       r for r in existentes

&#x20;       if normalizar\_texto(r.get("requisito", ""))

&#x20;       in {"placa trasera", "placa delantera"}

&#x20;   ]



&#x20;   if len(placas) < 2:

&#x20;       raise ValueError(

&#x20;           "No se encontraron PLACA TRASERA y PLACA DELANTERA "

&#x20;           "en checklist\_requisitos; no se agregó PRESENTA ENGOMADO."

&#x20;       )



&#x20;   placa\_posterior = max(placas, key=lambda r: int(r.get("orden") or 0))

&#x20;   nuevo\_orden = int(placa\_posterior.get("orden") or 0) + 1



&#x20;   privado.table("checklist\_requisitos").insert({

&#x20;       "categoria": placa\_posterior\["categoria"],

&#x20;       "requisito": nombre\_nuevo,

&#x20;       "requiere\_fecha": False,

&#x20;       "nombre\_campo\_fecha": None,

&#x20;       "activo": True,

&#x20;       "orden": nuevo\_orden

&#x20;   }).execute()





def estado\_respuesta(r):

&#x20;   if r is None:

&#x20;       return "SIN REGISTRO"

&#x20;   if r.get("no\_aplica"):

&#x20;       return "NO APLICA"

&#x20;   if r.get("respuesta") is True:

&#x20;       return "SÍ"

&#x20;   if r.get("respuesta") is False:

&#x20;       return "NO"

&#x20;   return "SIN REVISAR"





def construir\_concentrado(df, respuestas, requisitos):

&#x20;   columnas = {

&#x20;       "id": "ID revisión", "serie": "Serie", "placa": "Placa",

&#x20;       "linea": "Línea", "modelo": "Modelo", "unidad\_negocio": "Unidad de negocio",

&#x20;       "nombre\_cliente": "Nombre cliente", "almacen": "Almacén",

&#x20;       "usuario": "Usuario", "Sucursal": "Sucursal",

&#x20;       "Fecha de revisión": "Fecha de revisión", "estatus": "Estatus",

&#x20;       "observaciones": "Observaciones"

&#x20;   }

&#x20;   base = df\[list(columnas)].copy().rename(columns=columnas)

&#x20;   detalle = {(r\["revision\_id"], r\["requisito\_id"]): r for r in respuestas}

&#x20;   usados = {r\["requisito\_id"] for r in respuestas}

&#x20;   for req in sorted(requisitos, key=lambda r: (r.get("orden") or 0, r\["id"])):

&#x20;       if not req.get("activo") and req\["id"] not in usados:

&#x20;           continue

&#x20;       nombre = req\["requisito"].upper()

&#x20;       if nombre in base.columns:

&#x20;           nombre += f" ({req\['id']})"

&#x20;       filas = \[detalle.get((i, req\["id"])) for i in base\["ID revisión"]]

&#x20;       base\[nombre] = \[estado\_respuesta(r) for r in filas]

&#x20;       if req.get("requiere\_fecha") or any(r and r.get("fecha\_vencimiento") for r in filas):

&#x20;           campo = (req.get("nombre\_campo\_fecha") or f"FECHA {nombre}").upper()

&#x20;           if campo in base.columns:

&#x20;               campo += f" ({req\['id']})"

&#x20;           base\[campo] = pd.to\_datetime(\[r.get("fecha\_vencimiento") if r else None for r in filas], errors="coerce")

&#x20;   return base





def tabla\_visible(df):

&#x20;   vista = df.copy()

&#x20;   for col in vista.columns:

&#x20;       if pd.api.types.is\_datetime64\_any\_dtype(vista\[col]):

&#x20;           formato = "%d/%m/%Y %H:%M" if col == "Fecha de revisión" else "%d/%m/%Y"

&#x20;           vista\[col] = vista\[col].dt.strftime(formato)

&#x20;       vista\[col] = vista\[col].astype(object).where(vista\[col].notna(), "—").replace("", "—")

&#x20;   return vista





def config\_tabla(df):

&#x20;   config = {col: st.column\_config.DatetimeColumn(format="DD/MM/YYYY HH:mm" if col == "Fecha de revisión" else "DD/MM/YYYY") for col in df.columns if pd.api.types.is\_datetime64\_any\_dtype(df\[col])}

&#x20;   for col in ("Serie", "Placa"):

&#x20;       if col in df.columns:

&#x20;           config\[col] = st.column\_config.TextColumn(pinned=True, width="medium")

&#x20;   for col in df.columns:

&#x20;       if col not in config and len(col) > 22:

&#x20;           config\[col] = st.column\_config.Column(width="large")

&#x20;   return config





def excel\_concentrado(df):

&#x20;   from openpyxl.styles import Font, PatternFill, Alignment

&#x20;   from openpyxl.utils import get\_column\_letter

&#x20;   salida = BytesIO()

&#x20;   with pd.ExcelWriter(salida, engine="openpyxl") as writer:

&#x20;       df.to\_excel(writer, sheet\_name="Concentrado", index=False)

&#x20;       ws = writer.sheets\["Concentrado"]

&#x20;       ws.freeze\_panes = "D2"

&#x20;       ws.auto\_filter.ref = ws.dimensions

&#x20;       ws.row\_dimensions\[1].height = 32

&#x20;       for j, col in enumerate(df.columns, 1):

&#x20;           celda = ws.cell(1, j)

&#x20;           celda.fill = PatternFill("solid", fgColor="213769")

&#x20;           celda.font = Font(bold=True, color="FFFFFF")

&#x20;           celda.alignment = Alignment(wrap\_text=True, vertical="center")

&#x20;           ancho = max(\[len(str(col))] + \[len(str(v)) for v in df\[col].dropna().head(1000)])

&#x20;           ws.column\_dimensions\[get\_column\_letter(j)].width = min(45, max(14, ancho + 3))

&#x20;           for fila in range(2, ws.max\_row + 1):

&#x20;               c = ws.cell(fila, j)

&#x20;               if isinstance(c.value, datetime):

&#x20;                   c.number\_format = "dd/mm/yyyy hh:mm" if col == "Fecha de revisión" else "dd/mm/yyyy"

&#x20;               elif isinstance(c.value, str):

&#x20;                   c.data\_type = "s"

&#x20;                   colores = {"SÍ": ("EEF2F8", "004876"), "NO": ("FFB700", "213769"), "SIN REVISAR": ("EEF2F8", "213769"), "NO APLICA": ("EEF2F8", "213769"), "SIN REGISTRO": ("EEF2F8", "213769")}

&#x20;                   if c.value in colores:

&#x20;                       fondo, letra = colores\[c.value]

&#x20;                       c.fill = PatternFill("solid", fgColor=fondo)

&#x20;                       c.font = Font(color=letra)

&#x20;   return salida.getvalue()





def descargar\_excel(tablas, nombre):



&#x20;   salida = BytesIO()



&#x20;   with pd.ExcelWriter(

&#x20;       salida,

&#x20;       engine="openpyxl"

&#x20;   ) as writer:



&#x20;       for hoja, datos in tablas.items():

&#x20;           datos.to\_excel(

&#x20;               writer,

&#x20;               sheet\_name=hoja,

&#x20;               index=False

&#x20;           )



&#x20;   st.download\_button(

&#x20;       "📥 Descargar Excel",

&#x20;       data=salida.getvalue(),

&#x20;       file\_name=nombre,

&#x20;       mime=(

&#x20;           "application/vnd.openxmlformats-"

&#x20;           "officedocument.spreadsheetml.sheet"

&#x20;       )

&#x20;   )





\# =====================================

\# ENCABEZADO

\# =====================================



st.image(LOGO\_CASANOVA, width=300)

st.subheader("LISTA DE VERIFICACIÓN DE CASANOVA")

st.caption("CONTROL DE TRÁMITES VEHICULARES")



st.divider()



\# =====================================

\# INICIO DE SESIÓN

\# =====================================



if "usuario\_id" not in st.session\_state:



&#x20;   st.subheader("🔐 Iniciar sesión")



&#x20;   with st.form("login"):



&#x20;       correo = st.text\_input("Usuario o correo electrónico")



&#x20;       password = st.text\_input(

&#x20;           "Contraseña",

&#x20;           type="password"

&#x20;       )



&#x20;       entrar = st.form\_submit\_button(

&#x20;           "Iniciar sesión"

&#x20;       )



&#x20;   if entrar:



&#x20;       try:

&#x20;           identificador = correo.strip().lower()

&#x20;           if "@" not in identificador:

&#x20;               privado = cliente\_privado()

&#x20;               filas = privado.table("perfiles").select("id,activo").eq("usuario", identificador).execute().data

&#x20;               if not filas or not filas\[0]\["activo"]:

&#x20;                   raise ValueError("Acceso inválido")

&#x20;               identificador = privado.auth.admin.get\_user\_by\_id(filas\[0]\["id"]).user.email

&#x20;           resultado = db.auth.sign\_in\_with\_password({

&#x20;               "email": identificador,

&#x20;               "password": password

&#x20;           })



&#x20;           st.session\_state.usuario\_id = (

&#x20;               resultado.user.id

&#x20;           )



&#x20;           st.rerun()



&#x20;       except Exception:

&#x20;           st.error("Usuario o contraseña incorrectos.")



&#x20;   st.stop()



\# =====================================

\# PERFIL Y PERMISOS

\# =====================================



try:



&#x20;   perfiles = (

&#x20;       db.table("perfiles")

&#x20;       .select("\*")

&#x20;       .eq("id", st.session\_state.usuario\_id)

&#x20;       .execute()

&#x20;       .data

&#x20;   )



&#x20;   if not perfiles or not perfiles\[0]\["activo"]:

&#x20;       st.error("Tu usuario no tiene acceso activo.")



&#x20;       if st.button("Volver al inicio"):

&#x20;           st.session\_state.clear()

&#x20;           st.rerun()



&#x20;       st.stop()



&#x20;   perfil = perfiles\[0]



except Exception:

&#x20;   st.error("No fue posible consultar tu perfil.")



&#x20;   if st.button("Iniciar sesión nuevamente"):

&#x20;       st.session\_state.clear()

&#x20;       st.rerun()



&#x20;   st.stop()



rol\_actual = perfil\["rol"]

es\_maestro = rol\_actual == "maestro"

es\_admin = rol\_actual in ("maestro", "administrador")

consulta\_general = es\_admin or rol\_actual == "administracion\_flota"

puede\_capturar = es\_admin or rol\_actual == "capturista"

ROLES = \["capturista", "administrador", "administracion\_flota", "maestro"]

ETIQUETAS = {"capturista": "Capturista", "administrador": "Administrador operativo", "administracion\_flota": "Administración de Flota", "maestro": "Maestro"}



usuario\_id = perfil\["id"]

nombre\_usuario = perfil\["nombre"]



\# =====================================

\# SUCURSALES

\# =====================================



try:



&#x20;   sucursales = (

&#x20;       db.table("sucursales")

&#x20;       .select("\*")

&#x20;       .eq("activa", True)

&#x20;       .execute()

&#x20;       .data

&#x20;   )



except Exception:

&#x20;   st.error("No fue posible consultar las sucursales.")

&#x20;   st.stop()



mapa\_sucursales = {

&#x20;   s\["id"]: s\["nombre"]

&#x20;   for s in sucursales

}



\# =====================================

\# MENÚ

\# =====================================



opciones = (\["Capturar checklist"] if puede\_capturar else \[]) + \["Historial", "Dashboard", "Mi contraseña"]

if consulta\_general:

&#x20;   opciones.extend(\["Gestión ASIG", "Carga de ASIG"])

if es\_maestro:

&#x20;   opciones.append("Administración")

if st.session\_state.get("modulo") not in opciones:

&#x20;   st.session\_state\["modulo"] = opciones\[0]

a, b, c = st.columns(\[5, 2, 1])

a.caption("Control documental vehicular")

b.write(f"\*\*{nombre\_usuario}\*\* · {ETIQUETAS.get(rol\_actual, rol\_actual)}")

if c.button("Cerrar sesión"):

&#x20;   try:

&#x20;       db.auth.sign\_out()

&#x20;   finally:

&#x20;       st.session\_state.clear()

&#x20;   st.rerun()

modulo = st.radio("Menú principal", opciones, horizontal=True, key="modulo", label\_visibility="collapsed")

if st.button("Actualizar base maestra"):

&#x20;   try:

&#x20;       cargar\_base.clear()

&#x20;       cargar\_base()

&#x20;       st.success("Base actualizada")

&#x20;   except Exception:

&#x20;       st.error("No se pudo actualizar la base.")



\# =====================================

\# CAPTURA DE CHECKLIST

\# =====================================



if modulo == "Capturar checklist" and puede\_capturar:



&#x20;   st.subheader("🔎 Consulta de vehículos")



&#x20;   if not mapa\_sucursales:

&#x20;       st.warning("No tienes una sucursal asignada.")

&#x20;       st.stop()



&#x20;   sucursal\_id = st.selectbox(

&#x20;       "Sucursal de captura",

&#x20;       list(mapa\_sucursales.keys()),

&#x20;       format\_func=lambda x: mapa\_sucursales\[x]

&#x20;   )





&#x20;   try:

&#x20;       df = cargar\_base()



&#x20;       st.caption(f"Base conectada | {len(df):,} vehículos | Actualizada: {pd.Timestamp(df.attrs\['actualizada']).tz\_convert('America/Mexico\_City').strftime('%d/%m/%Y %H:%M')}")



&#x20;   except Exception:

&#x20;       st.error("No fue posible consultar la API maestra.")

&#x20;       st.stop()



&#x20;   busqueda = st.text\_input(

&#x20;       "Buscar por serie o placa",

&#x20;       key="busqueda\_serie", value=st.session\_state.pop("serie\_para\_abrir", ""),

&#x20;       placeholder="Serie completa, últimos 9 caracteres o placa"

&#x20;   )



&#x20;   if busqueda:



&#x20;       busqueda = normalizar\_serie(busqueda)



&#x20;       if not busqueda:

&#x20;           st.warning("Ingresa una serie o placa válida.")

&#x20;           st.stop()



&#x20;       placas = df\["Placa"].apply(normalizar\_serie)

&#x20;       coincide\_placa = placas.eq(busqueda) \& \~placas.isin(

&#x20;           \["", "SINPLACA", "SINPLACAS", "SININFORMACION", "NAN", "NONE", "NA", "NOAPLICA"]

&#x20;       )

&#x20;       coincide\_serie = df\["Serie"].eq(busqueda) if len(busqueda) >= 9 else pd.Series(False, index=df.index)

&#x20;       if len(busqueda) == 9:

&#x20;           coincide\_serie = coincide\_serie | df\["Serie"].str.endswith(busqueda, na=False)



&#x20;       resultados = df\[coincide\_serie | coincide\_placa]



&#x20;       if resultados.empty:

&#x20;           st.error("No encontramos la unidad.")

&#x20;           st.stop()



&#x20;       seleccion = st.selectbox(

&#x20;           "Vehículo encontrado",

&#x20;           resultados.index.tolist(),

&#x20;           format\_func=lambda i: (

&#x20;               f"{resultados.loc\[i, 'Serie']} | "

&#x20;               f"{resultados.loc\[i, 'Linea']} | "

&#x20;               f"{resultados.loc\[i, 'Placa']}"

&#x20;           )

&#x20;       )



&#x20;       unidad = resultados.loc\[seleccion]

&#x20;       serie = unidad\["Serie"]



&#x20;       st.divider()

&#x20;       st.subheader("📋 Información del vehículo")



&#x20;       c1, c2, c3 = st.columns(3)



&#x20;       c1.metric("Marca", mostrar(unidad\["Marca"]))

&#x20;       c2.metric("Línea", mostrar(unidad\["Linea"]))

&#x20;       c3.metric("Modelo", mostrar(unidad\["Modelo"]))



&#x20;       c1, c2, c3 = st.columns(3)



&#x20;       c1.metric("Placa", mostrar(unidad\["Placa"]))



&#x20;       c2.metric(

&#x20;           "Unidad de negocio",

&#x20;           mostrar(unidad\["Unidad de Negocio"])

&#x20;       )



&#x20;       c3.metric(

&#x20;           "Cliente",

&#x20;           mostrar(unidad\["Nombre Cliente"])

&#x20;       )



&#x20;       st.write("\*\*Serie completa:\*\*", serie)



&#x20;       st.write(

&#x20;           "\*\*Estatus:\*\*", mostrar(unidad\["Estatus"])

&#x20;       )



&#x20;       st.write("\*\*Subestatus:\*\*", mostrar(unidad\["Subestatus"]))

&#x20;       st.write(

&#x20;           "\*\*Almacén:\*\*",

&#x20;           mostrar(unidad\["Almacen"])

&#x20;       )



&#x20;       # =============================

&#x20;       # FOLIOS ASIG

&#x20;       # =============================



&#x20;       st.divider()

&#x20;       st.subheader("📂 Folios ASIG")

&#x20;       try:

&#x20;           panel\_asig(serie, consulta\_general, "captura")

&#x20;       except Exception:

&#x20;           st.warning("No fue posible consultar o guardar los ASIG.")



&#x20;       # =============================

&#x20;       # CHECKLIST DINÁMICO

&#x20;       # =============================



&#x20;       st.divider()

&#x20;       st.subheader("📝 Checklist documental")



&#x20;       try:

&#x20;           # Agrega PRESENTA ENGOMADO una sola vez, sin duplicarlo.

&#x20;           asegurar\_requisito\_engomado()



&#x20;           requisitos = (

&#x20;               db.table("checklist\_requisitos")

&#x20;               .select("\*")

&#x20;               .eq("activo", True)

&#x20;               .order("orden")

&#x20;               .execute()

&#x20;               .data

&#x20;           )



&#x20;       except Exception as error:

&#x20;           st.error("No fue posible cargar el checklist ni verificar PRESENTA ENGOMADO.")

&#x20;           st.caption(f"Diagnóstico: {type(error).\_\_name\_\_}: {error}")

&#x20;           st.stop()



&#x20;       if not requisitos:

&#x20;           st.warning("No existen requisitos activos.")

&#x20;           st.stop()



&#x20;       ultima = db.table("checklist\_revisiones").select("id,fecha\_revision,usuario,sucursal\_id,estatus").eq("serie", serie).order("fecha\_revision", desc=True).order("id", desc=True).limit(1).execute().data

&#x20;       previas = {}

&#x20;       if ultima:

&#x20;           previas = {r\["requisito\_id"]: r for r in db.table("checklist\_respuestas").select("\*").eq("revision\_id", ultima\[0]\["id"]).execute().data}

&#x20;           anterior = ultima\[0]

&#x20;           fecha\_anterior = pd.Timestamp(anterior\["fecha\_revision"]).tz\_convert("America/Mexico\_City").strftime("%d/%m/%Y %H:%M")

&#x20;           st.caption(f"Última revisión accesible: {fecha\_anterior} · {anterior\['usuario']} · {mapa\_sucursales.get(anterior\['sucursal\_id'], 'Sucursal no visible')} · {anterior\['estatus']}")

&#x20;       respuestas = \[]



&#x20;       with st.container():



&#x20;           categoria\_anterior = None



&#x20;           for r in requisitos:



&#x20;               if r\["categoria"] != categoria\_anterior:



&#x20;                   st.markdown(

&#x20;                       f"### {r\['categoria'].upper()}"

&#x20;                   )



&#x20;                   categoria\_anterior = r\["categoria"]



&#x20;               clave = f"{serie}\_{sucursal\_id}\_{r\['id']}\_{ultima\[0]\['id'] if ultima else 0}"

&#x20;               previa = previas.get(r\["id"], {})

&#x20;               opciones\_respuesta = \["Sí", "No"] + (\["No aplica"] if permite\_no\_aplica(r\["requisito"]) else \[])

&#x20;               anterior\_respuesta = {"SÍ": "Sí", "NO": "No", "NO APLICA": "No aplica"}.get(estado\_respuesta(previa))

&#x20;               indice = opciones\_respuesta.index(anterior\_respuesta) if anterior\_respuesta in opciones\_respuesta else None



&#x20;               respuesta = st.radio(

&#x20;                   r\["requisito"].upper(),

&#x20;                   opciones\_respuesta,

&#x20;                   index=indice,

&#x20;                   horizontal=True,

&#x20;                   key=f"respuesta\_{clave}"

&#x20;               )



&#x20;               fecha = None



&#x20;               if r\["requiere\_fecha"]:



&#x20;                   fecha = st.date\_input(

&#x20;                       r\["nombre\_campo\_fecha"] or "Fecha",

&#x20;                       value=date.fromisoformat(previa\["fecha\_vencimiento"]) if previa.get("fecha\_vencimiento") else None,

&#x20;                       format="DD/MM/YYYY",

&#x20;                       min\_value=date(1990, 1, 1),

&#x20;                       max\_value=date(2100, 12, 31),

&#x20;                       key=f"fecha\_{clave}"

&#x20;                   )



&#x20;               observacion = st.text\_input(

&#x20;                   "Observaciones (opcional)",

&#x20;                   value=previa.get("observaciones") or "",

&#x20;                   key=f"obs\_{clave}"

&#x20;               )



&#x20;               respuestas.append({

&#x20;                   "requisito\_id": r\["id"],

&#x20;                   "respuesta": {

&#x20;                       "Sí": True,

&#x20;                       "No": False,

&#x20;                       "No aplica": None,

&#x20;                       None: None

&#x20;                   }\[respuesta],

&#x20;                   "no\_aplica": respuesta == "No aplica",

&#x20;                   "fecha\_vencimiento": (

&#x20;                       fecha.isoformat()

&#x20;                       if fecha and respuesta == "Sí" else None

&#x20;                   ),

&#x20;                   "observaciones": observacion

&#x20;               })



&#x20;               st.divider()



&#x20;           observaciones\_generales = st.text\_area(

&#x20;               "Observaciones generales", key=f"obs\_general\_{serie}\_{sucursal\_id}"

&#x20;           )



&#x20;           faltantes = \[req\["requisito"] for req, r in zip(requisitos, respuestas) if r\["respuesta"] is None and not r\["no\_aplica"]]

&#x20;           st.progress((len(requisitos)-len(faltantes))/len(requisitos), text=f"{len(requisitos)-len(faltantes)} de {len(requisitos)} contestadas")

&#x20;           if faltantes:

&#x20;               st.warning("Falta contestar: " + ", ".join(faltantes))

&#x20;           firma = repr((serie, sucursal\_id, respuestas, observaciones\_generales))

&#x20;           guardado = st.session\_state.get("ultimo\_guardado") == firma

&#x20;           guardar = st.button("Guardar checklist", disabled=bool(faltantes) or guardado, type="primary")

&#x20;           if guardado:

&#x20;               st.success("Esta captura ya fue guardada. Modifica las respuestas o inicia una nueva revisión.")

&#x20;               if st.button("Nueva revisión"):

&#x20;                   st.session\_state.pop("ultimo\_guardado", None)

&#x20;                   st.rerun()



&#x20;       if guardar:



&#x20;           sin\_revisar = sum(

&#x20;               r\["respuesta"] is None and not r\["no\_aplica"]

&#x20;               for r in respuestas

&#x20;           )



&#x20;           pendientes = sum(

&#x20;               r\["respuesta"] is False

&#x20;               for r in respuestas

&#x20;           )



&#x20;           if sin\_revisar:

&#x20;               st.warning("Responde todos los requisitos antes de guardar.")

&#x20;               st.stop()

&#x20;           elif pendientes:

&#x20;               estatus = "Con pendientes"

&#x20;           else:

&#x20;               estatus = "Completo"



&#x20;           revision = {

&#x20;               "serie": serie,

&#x20;               "placa": mostrar(unidad\["Placa"]),

&#x20;               "linea": mostrar(unidad\["Linea"]),

&#x20;               "version": mostrar(unidad\["Version"]),

&#x20;               "modelo": mostrar(unidad\["Modelo"]),

&#x20;               "unidad\_negocio": mostrar(

&#x20;                   unidad\["Unidad de Negocio"]

&#x20;               ),

&#x20;               "nombre\_cliente": mostrar(

&#x20;                   unidad\["Nombre Cliente"]

&#x20;               ),

&#x20;               "almacen": mostrar(unidad\["Almacen"]),

&#x20;               "usuario": nombre\_usuario,

&#x20;               "usuario\_id": usuario\_id,

&#x20;               "sucursal\_id": sucursal\_id,

&#x20;               "estatus": estatus,

&#x20;               "observaciones": observaciones\_generales

&#x20;           }



&#x20;           try:

&#x20;               resultado = db.rpc("guardar\_checklist\_atomico", {"p\_revision": revision, "p\_respuestas": respuestas}).execute()

&#x20;               st.session\_state\["ultimo\_guardado"] = firma

&#x20;               st.success(f"Checklist guardado correctamente. Registro: {resultado.data}")

&#x20;               st.rerun()

&#x20;           except Exception:

&#x20;               st.error("No se confirmó el guardado. Revisa el historial antes de reintentar.")



\# =====================================

\# HISTORIAL

\# =====================================



elif modulo == "Historial":



&#x20;   st.subheader("📚 Historial de checklists")



&#x20;   try:

&#x20;       revisiones = consultar\_tabla("checklist\_revisiones")

&#x20;       respuestas = consultar\_tabla("checklist\_respuestas")

&#x20;       requisitos = consultar\_tabla("checklist\_requisitos")

&#x20;       df = pd.DataFrame(revisiones)



&#x20;       if df.empty:

&#x20;           st.info("No hay registros disponibles.")

&#x20;       else:

&#x20;           df\["Sucursal"] = df\["sucursal\_id"].map(mapa\_sucursales).fillna("Sin información")

&#x20;           df\["Fecha de revisión"] = pd.to\_datetime(df\["fecha\_revision"], utc=True, errors="coerce", format="mixed").dt.tz\_convert("America/Mexico\_City").dt.tz\_localize(None)

&#x20;           df = df.sort\_values("Fecha de revisión", ascending=False)

&#x20;           c1, c2, c3 = st.columns(3)

&#x20;           a, b, c = st.columns(3)

&#x20;           texto = a.text\_input("Serie o placa")

&#x20;           suc = b.selectbox("Sucursal", \["Todas"] + sorted(df\["Sucursal"].unique().tolist()))

&#x20;           df\_capturistas = df if suc == "Todas" else df\[df\["Sucursal"].eq(suc)]

&#x20;           capt = c.selectbox("Capturista", \["Todos"] + sorted(df\_capturistas\["usuario"].dropna().unique().tolist()))

&#x20;           a, b, c = st.columns(3)

&#x20;           estado = a.selectbox("Estatus", \["Todos"] + sorted(df\["estatus"].dropna().unique().tolist()))

&#x20;           desde = b.date\_input("Fecha inicial", value=None, format="DD/MM/YYYY")

&#x20;           hasta = c.date\_input("Fecha final", value=None, format="DD/MM/YYYY")

&#x20;           if desde and hasta and desde > hasta:

&#x20;               st.warning("La fecha inicial debe ser anterior o igual a la final.")

&#x20;               st.stop()

&#x20;           if texto.strip():

&#x20;               t = texto.strip()

&#x20;               df = df\[df\["serie"].str.contains(t, case=False, regex=False, na=False) | df\["placa"].str.contains(t, case=False, regex=False, na=False)]

&#x20;           if suc != "Todas":

&#x20;               df = df\[df\["Sucursal"].eq(suc)]

&#x20;           if capt != "Todos":

&#x20;               df = df\[df\["usuario"].eq(capt)]

&#x20;           if estado != "Todos":

&#x20;               df = df\[df\["estatus"].eq(estado)]

&#x20;           if desde:

&#x20;               df = df\[df\["Fecha de revisión"] >= pd.Timestamp(desde)]

&#x20;           if hasta:

&#x20;               df = df\[df\["Fecha de revisión"] < pd.Timestamp(hasta) + pd.Timedelta(days=1)]

&#x20;           c1.metric("Revisiones", len(df))

&#x20;           c2.metric("Completas", int(df\["estatus"].eq("Completo").sum()))

&#x20;           c3.metric("No completas", int(df\["estatus"].ne("Completo").sum()))

&#x20;           concentrado = construir\_concentrado(df, respuestas, requisitos)

&#x20;           snapshots = consultar\_tabla("checklist\_asig")

&#x20;           por\_revision = {}

&#x20;           for f in snapshots:

&#x20;               por\_revision.setdefault(f\["revision\_id"], \[]).append(f)

&#x20;           concentrado\["ASIG al guardar"] = \[" | ".join(f\["folio"]+" ("+f\["situacion"]+")" for f in por\_revision.get(i, \[])) for i in concentrado\["ID revisión"]]

&#x20;           concentrado\["Trámites ASIG al guardar"] = \[" | ".join(f\["folio"]+": "+(", ".join(f\["datos\_asig"].get("tramites") or \[]) or f\["datos\_asig"].get("conceptos") or "Sin detalle") for f in por\_revision.get(i, \[])) for i in concentrado\["ID revisión"]]

&#x20;           st.caption("ASIG históricos: una celda vacía puede corresponder a una revisión anterior a la implementación o sin folios.")

&#x20;           st.caption(f"{len(concentrado):,} revisiones encontradas")

&#x20;           st.dataframe(tabla\_visible(concentrado), hide\_index=True, use\_container\_width=True,

&#x20;                        column\_config=config\_tabla(tabla\_visible(concentrado)))

&#x20;           if not concentrado.empty:

&#x20;               st.download\_button("📥 Descargar concentrado Excel", data=excel\_concentrado(concentrado), file\_name="Casanova\_Checklists.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

&#x20;   except Exception:

&#x20;       st.error("No fue posible consultar el historial.")



\# =====================================

\# DASHBOARD

\# =====================================



elif modulo == "Dashboard":

&#x20;   st.subheader("Resumen ejecutivo | Control documental")

&#x20;   colores = {"SÍ": "#004876", "NO": "#FFB700", "NO APLICA": "#D2DCEB",

&#x20;              "SIN REVISAR": "#8493AD", "SIN REGISTRO": "#8493AD",

&#x20;              "Completo": "#004876", "Con pendientes": "#FFB700",

&#x20;              "Histórico incompleto": "#8493AD", "No aplica": "#D2DCEB"}

&#x20;   try:

&#x20;       df = pd.DataFrame(consultar\_tabla("checklist\_revisiones"))

&#x20;       respuestas = consultar\_tabla("checklist\_respuestas")

&#x20;       requisitos = consultar\_tabla("checklist\_requisitos")

&#x20;       activos = sorted(\[r for r in requisitos if r.get("activo")], key=lambda r: (r.get("orden") or 0, r\["id"]))

&#x20;       if df.empty or not activos:

&#x20;           st.info("No hay revisiones o requisitos activos disponibles.")

&#x20;           st.stop()

&#x20;       df\["Sucursal"] = df\["sucursal\_id"].map(mapa\_sucursales).fillna("Sin información")

&#x20;       df\["Unidad de negocio"] = (

&#x20;           df\["unidad\_negocio"]

&#x20;           .fillna("Sin información")

&#x20;           .astype(str)

&#x20;           .str.strip()

&#x20;           .replace("", "Sin información")

&#x20;       )

&#x20;       df\["Fecha de revisión"] = pd.to\_datetime(df\["fecha\_revision"], utc=True, errors="coerce", format="mixed").dt.tz\_convert("America/Mexico\_City").dt.tz\_localize(None)

&#x20;       ids\_vigentes = set()

&#x20;       offset = 0

&#x20;       while True:

&#x20;           bloque = db.rpc("revisiones\_vigentes\_autorizadas").order("id").range(offset, offset+499).execute().data

&#x20;           ids\_vigentes.update(r\["id"] for r in bloque)

&#x20;           if len(bloque) < 500: break

&#x20;           offset += 500

&#x20;       historial\_visible = df.copy()

&#x20;       df = df\[df\["id"].isin(ids\_vigentes)]

&#x20;       ult = df.sort\_values(\["Fecha de revisión", "id"], na\_position="first").drop\_duplicates("serie", keep="last").copy()

&#x20;       lookup = {(r\["revision\_id"], r\["requisito\_id"]): r for r in respuestas}

&#x20;       nombres = {r\["id"]: r\["requisito"] for r in activos}

&#x20;       largo = pd.DataFrame(\[{"id": i, "Sucursal": sucursal, "Requisito": nombres\[r\["id"]], "Respuesta": estado\_respuesta(lookup.get((i,r\["id"])))} for i,sucursal in zip(ult\["id"],ult\["Sucursal"]) for r in activos], columns=\["id", "Sucursal", "Requisito", "Respuesta"])

&#x20;       es\_antra = largo\["Requisito"].map(permite\_no\_aplica).astype(bool)

&#x20;       ids\_no\_aplica = set(largo.loc\[es\_antra \& largo\["Respuesta"].eq("NO APLICA"), "id"])

&#x20;       # Respuestas históricas no permitidas requieren revisión, sin alterar la BD.

&#x20;       largo.loc\[\~es\_antra \& largo\["Respuesta"].eq("NO APLICA"), "Respuesta"] = "SIN REVISAR"

&#x20;       def clasificar(g):

&#x20;           estados = set(g\["Respuesta"])

&#x20;           if "NO" in estados: return "Con pendientes"

&#x20;           if estados \& {"SIN REVISAR", "SIN REGISTRO"}: return "Histórico incompleto"

&#x20;           if estados == {"NO APLICA"}: return "Histórico incompleto"

&#x20;           return "Completo"

&#x20;       ult\["Resultado"] = ult\["id"].map({i: clasificar(g) for i,g in largo.groupby("id")})

&#x20;       def limpiar\_dashboard():

&#x20;           for k, v in {"dash\_serie":"", "dash\_suc":"Todas", "dash\_capt":"Todos", "dash\_unidad\_negocio":"Todas", "dash\_resultado":"Todos", "dash\_doc":"Todos", "dash\_desde":None, "dash\_hasta":None}.items():

&#x20;               st.session\_state\[k] = v

&#x20;           st.session\_state.pop("dash\_filtro", None)

&#x20;           st.session\_state\["dash\_reset"] = st.session\_state.get("dash\_reset", 0) + 1

&#x20;       def cambiar\_filtros\_dashboard():

&#x20;           st.session\_state.pop("dash\_filtro", None)

&#x20;           st.session\_state.pop("unidad\_detalle", None)

&#x20;           st.session\_state\["dash\_reset"] = st.session\_state.get("dash\_reset", 0) + 1

&#x20;       a,b,c = st.columns(3)

&#x20;       texto = a.text\_input("Serie o placa", key="dash\_serie", on\_change=cambiar\_filtros\_dashboard)

&#x20;       suc = b.selectbox("Sucursal", \["Todas"] + sorted(ult\["Sucursal"].unique()), key="dash\_suc", on\_change=cambiar\_filtros\_dashboard)

&#x20;       capturas = ult if suc == "Todas" else ult\[ult\["Sucursal"].eq(suc)]

&#x20;       opciones\_capt = \["Todos"] + sorted(capturas\["usuario"].dropna().unique())

&#x20;       if st.session\_state.get("dash\_capt") not in opciones\_capt:

&#x20;           st.session\_state\["dash\_capt"] = "Todos"

&#x20;       capt = c.selectbox("Capturista", opciones\_capt, key="dash\_capt", on\_change=cambiar\_filtros\_dashboard)



&#x20;       # Las opciones de Unidad de negocio respetan primero la sucursal

&#x20;       # y el capturista seleccionados, igual que el filtro de capturista.

&#x20;       base\_unidad\_negocio = ult.copy()

&#x20;       if suc != "Todas":

&#x20;           base\_unidad\_negocio = base\_unidad\_negocio\[base\_unidad\_negocio\["Sucursal"].eq(suc)]

&#x20;       if capt != "Todos":

&#x20;           base\_unidad\_negocio = base\_unidad\_negocio\[base\_unidad\_negocio\["usuario"].eq(capt)]

&#x20;       opciones\_unidad\_negocio = \["Todas"] + sorted(

&#x20;           base\_unidad\_negocio\["Unidad de negocio"].dropna().unique().tolist()

&#x20;       )

&#x20;       if st.session\_state.get("dash\_unidad\_negocio") not in opciones\_unidad\_negocio:

&#x20;           st.session\_state\["dash\_unidad\_negocio"] = "Todas"

&#x20;       unidad\_negocio = st.selectbox(

&#x20;           "Unidad de Negocio",

&#x20;           opciones\_unidad\_negocio,

&#x20;           key="dash\_unidad\_negocio",

&#x20;           on\_change=cambiar\_filtros\_dashboard

&#x20;       )



&#x20;       a,b,c = st.columns(3)

&#x20;       if st.session\_state.get("dash\_resultado") not in \["Todos","Completo","Con pendientes","No aplica"]:

&#x20;           st.session\_state\["dash\_resultado"] = "Todos"

&#x20;       resultado = a.selectbox("Situación general", \["Todos","Completo","Con pendientes","No aplica"], key="dash\_resultado", on\_change=cambiar\_filtros\_dashboard)

&#x20;       desde = b.date\_input("Fecha inicial", value=None, format="DD/MM/YYYY", key="dash\_desde", on\_change=cambiar\_filtros\_dashboard)

&#x20;       hasta = c.date\_input("Fecha final", value=None, format="DD/MM/YYYY", key="dash\_hasta", on\_change=cambiar\_filtros\_dashboard)

&#x20;       doc = st.selectbox("Documento pendiente", \["Todos"]+list(dict.fromkeys(nombres.values())), key="dash\_doc", on\_change=cambiar\_filtros\_dashboard)

&#x20;       st.button("Limpiar filtros", on\_click=limpiar\_dashboard)

&#x20;       if desde and hasta and desde > hasta:

&#x20;           st.warning("Revisa el periodo seleccionado.")

&#x20;           st.stop()

&#x20;       if texto.strip():

&#x20;           t = texto.strip()

&#x20;           ult = ult\[ult\["serie"].str.contains(t, case=False, regex=False, na=False) | ult\["placa"].str.contains(t, case=False, regex=False, na=False)]

&#x20;       if suc != "Todas": ult = ult\[ult\["Sucursal"].eq(suc)]

&#x20;       if capt != "Todos": ult = ult\[ult\["usuario"].eq(capt)]

&#x20;       if unidad\_negocio != "Todas":

&#x20;           ult = ult\[ult\["Unidad de negocio"].eq(unidad\_negocio)]

&#x20;       if desde: ult = ult\[ult\["Fecha de revisión"] >= pd.Timestamp(desde)]

&#x20;       if hasta: ult = ult\[ult\["Fecha de revisión"] < pd.Timestamp(hasta) + pd.Timedelta(days=1)]

&#x20;       if resultado == "No aplica":

&#x20;           ult = ult\[ult\["id"].isin(ids\_no\_aplica)]

&#x20;       elif resultado != "Todos":

&#x20;           ult = ult\[ult\["Resultado"].eq(resultado)]

&#x20;       if doc != "Todos": ult = ult\[ult\["id"].isin(largo.loc\[largo\["Requisito"].eq(doc) \& largo\["Respuesta"].eq("NO"), "id"])]

&#x20;       largo = largo\[largo\["id"].isin(ult\["id"])]

&#x20;       metricas = st.container()

&#x20;       pendientes\_base = \[]

&#x20;       hoy = pd.Timestamp.now(tz="America/Mexico\_City").tz\_localize(None).normalize()

&#x20;       for \_, unidad in ult.iterrows():

&#x20;           historial = historial\_visible\[historial\_visible\["serie"] == unidad\["serie"]].sort\_values(\["Fecha de revisión", "id"], ascending=False)

&#x20;           for req in activos:

&#x20;               if estado\_respuesta(lookup.get((unidad\["id"], req\["id"]))) != "NO":

&#x20;                   continue

&#x20;               inicio = unidad\["Fecha de revisión"]

&#x20;               for \_, anterior in historial.iterrows():

&#x20;                   if estado\_respuesta(lookup.get((anterior\["id"], req\["id"]))) != "NO":

&#x20;                       break

&#x20;                   inicio = anterior\["Fecha de revisión"]

&#x20;               pendientes\_base.append({"id": unidad\["id"], "Serie": unidad\["serie"], "Placa": unidad\["placa"], "Línea": unidad\["linea"], "Modelo": unidad\["modelo"], "Cliente": unidad\["nombre\_cliente"], "Unidad de negocio": unidad\["unidad\_negocio"], "Almacén": unidad\["almacen"], "Sucursal": unidad\["Sucursal"], "Responsable": unidad\["usuario"], "Fecha de revisión": unidad\["Fecha de revisión"], "Pendiente": req\["requisito"], "Detectado desde (historial visible)": inicio, "Días de pendiente": (hoy-inicio.normalize()).days if pd.notna(inicio) else None})

&#x20;       rangos = \["0 a 7 días", "8 a 15 días", "16 a 30 días", "Más de 30 días"]

&#x20;       for fila in pendientes\_base:

&#x20;           dias = fila\["Días de pendiente"]

&#x20;           fila\["Rango"] = (rangos\[0] if dias <= 7 else rangos\[1] if dias <= 15 else rangos\[2] if dias <= 30 else rangos\[3]) if pd.notna(dias) else "Sin fecha"

&#x20;       asig\_actual = \[]

&#x20;       series\_visibles = ult\["serie"].unique().tolist()

&#x20;       for inicio\_asig in range(0, len(series\_visibles), 100):

&#x20;           lote = series\_visibles\[inicio\_asig:inicio\_asig+100]

&#x20;           offset\_asig = 0

&#x20;           while True:

&#x20;               bloque = db.table("atenciones\_vehiculo").select("id,serie,folio,situacion,tramites,conceptos,fecha\_creacion,fecha\_registro,fecha\_conclusion,origen,registrado\_por,concluido\_por,estado\_atencion,observaciones").in\_("serie",lote).order("id").range(offset\_asig,offset\_asig+499).execute().data or \[]

&#x20;               asig\_actual.extend(bloque)

&#x20;               if len(bloque)<500: break

&#x20;               offset\_asig += 500

&#x20;       abiertos\_asig = \[f for f in asig\_actual if f.get("situacion")=="Abierto"]

&#x20;       concluidos\_asig = \[f for f in asig\_actual if f.get("situacion")=="Concluido"]

&#x20;       asociaciones = {(f\["serie"],normalizar\_texto(t)) for f in abiertos\_asig for t in (f.get("tramites") or \[])}

&#x20;       sin\_asig = \[f for f in pendientes\_base if (f\["Serie"],normalizar\_texto(f\["Pendiente"])) not in asociaciones]

&#x20;       def aplicar\_seleccion(tipo=None, valores=()):

&#x20;           if tipo and st.session\_state.get("dash\_filtro") == (tipo, tuple(valores)):

&#x20;               tipo = None

&#x20;           st.session\_state.pop("unidad\_detalle", None)

&#x20;           st.session\_state\["subir\_detalle"] = bool(tipo)

&#x20;           if tipo:

&#x20;               st.session\_state\["dash\_filtro"] = (tipo, tuple(valores))

&#x20;           else:

&#x20;               st.session\_state.pop("dash\_filtro", None)

&#x20;           st.session\_state\["dash\_reset"] = st.session\_state.get("dash\_reset", 0) + 1

&#x20;       st.markdown("<div id='detalle-unidades'></div>", unsafe\_allow\_html=True)

&#x20;       st.markdown("### Detalle de unidades")

&#x20;       if st.session\_state.pop("subir\_detalle", False):

&#x20;           components.html("""<script>try {const d=window.parent.document; const e=d.getElementById('detalle-unidades'); if(e)e.scrollIntoView({behavior:'smooth',block:'start'});}catch(e){}</script>""", height=0)

&#x20;       st.button("Limpiar selección de gráfica", on\_click=aplicar\_seleccion)

&#x20;       filtro=st.session\_state.get("dash\_filtro")

&#x20;       detalle=ult.copy()

&#x20;       if filtro:

&#x20;           tipo, valores=filtro

&#x20;           if tipo=="documento":

&#x20;               ids=largo.loc\[(largo\["Requisito"]==valores\[0]) \& (largo\["Respuesta"]==valores\[1]),"id"]

&#x20;               detalle=detalle\[detalle\["id"].isin(ids)]

&#x20;           elif tipo=="general":

&#x20;               detalle=detalle\[detalle\["Resultado"]==valores\[0]]

&#x20;           elif tipo=="asig":

&#x20;               series\_asig = {f\["serie"] for f in (abiertos\_asig if valores\[0]=="Abiertos" else concluidos\_asig)} if valores\[0]!="Sin vínculo" else {f\["Serie"] for f in sin\_asig}

&#x20;               detalle=detalle\[detalle\["serie"].isin(series\_asig)]

&#x20;           elif tipo=="antiguedad":

&#x20;               detalle=detalle\[detalle\["id"].isin(\[f\["id"] for f in pendientes\_base if f\["Rango"]==valores\[0]])]

&#x20;           else:

&#x20;               detalle=detalle\[(detalle\["Sucursal"]==valores\[0]) \& (detalle\["Resultado"]==valores\[1])]

&#x20;           st.caption("Selección: " + " · ".join(valores))

&#x20;       ult = detalle.copy()

&#x20;       largo = largo\[largo\["id"].isin(ult\["id"])]

&#x20;       ids = set(ult\["id"])

&#x20;       series = set(ult\["serie"])

&#x20;       pendientes\_base = \[f for f in pendientes\_base if f\["id"] in ids and (doc == "Todos" or f\["Pendiente"] == doc)]

&#x20;       abiertos\_asig = \[f for f in abiertos\_asig if f\["serie"] in series]

&#x20;       concluidos\_asig = \[f for f in concluidos\_asig if f\["serie"] in series]

&#x20;       sin\_asig = \[f for f in sin\_asig if f\["id"] in ids and (doc == "Todos" or f\["Pendiente"] == doc)]

&#x20;       with metricas:

&#x20;           n = len(ult); completos = int(ult\["Resultado"].eq("Completo").sum()); pendientes = int(ult\["Resultado"].eq("Con pendientes").sum())

&#x20;           aplicables = n

&#x20;           a,b,c,d = st.columns(4)

&#x20;           a.metric("Total de unidades", f"{n:,}")

&#x20;           b.metric("Cumplimiento general", f"{completos/aplicables:.1%}" if aplicables else "N/A")

&#x20;           c.metric("Unidades completas", f"{completos:,}")

&#x20;           d.metric("Unidades con pendientes (NO)", f"{pendientes:,}")

&#x20;           st.caption("Última revisión global por serie. Todos los indicadores corresponden a la selección. No aplica filtra unidades con al menos un permiso ANTRA no aplicable, sin afectar su cumplimiento. Los históricos incompletos no cuentan como completos.")

&#x20;       if ult.empty:

&#x20;           st.info("No hay unidades para los filtros seleccionados.")

&#x20;           st.stop()

&#x20;       if filtro and filtro\[0]=="asig":

&#x20;           visibles=set(detalle\["serie"])

&#x20;           if filtro\[1]\[0]=="Sin vínculo":

&#x20;               filas\_det=\[{k:v for k,v in f.items() if k!="id"} for f in sin\_asig if f\["Serie"] in visibles]

&#x20;           else:

&#x20;               folios\_det = \[f for f in (abiertos\_asig if filtro\[1]\[0]=="Abiertos" else concluidos\_asig) if f\["serie"] in visibles]

&#x20;               responsables = {}

&#x20;               for serie in sorted({f\["serie"] for f in folios\_det if f.get("registrado\_por") or f.get("concluido\_por")}):

&#x20;                   responsables.update({p\["id"]: p\["nombre"] for p in (db.rpc("responsables\_asig", {"p\_serie": serie}).execute().data or \[])})

&#x20;               filas\_det = tabla\_asig(folios\_det, responsables).to\_dict("records")

&#x20;               filas\_det = \[{"Serie": f\["serie"], \*\*r} for f,r in zip(folios\_det, filas\_det)]

&#x20;           if filas\_det:

&#x20;               st.dataframe(pd.DataFrame(filas\_det),hide\_index=True,use\_container\_width=True,column\_config=config\_tabla(pd.DataFrame(filas\_det)))

&#x20;               st.download\_button("Descargar seguimiento ASIG",excel\_concentrado(pd.DataFrame(filas\_det)),"Seguimiento\_ASIG.xlsx",mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

&#x20;       concentrado=construir\_concentrado(detalle,respuestas,requisitos)

&#x20;       concentrado\["Situación actual"] = detalle\["Resultado"].to\_numpy()

&#x20;       for etiqueta, filas\_asig in \[("ASIG abiertos actuales", abiertos\_asig), ("ASIG concluidos actuales", concluidos\_asig)]:

&#x20;           por\_serie = {}

&#x20;           for f in filas\_asig:

&#x20;               por\_serie.setdefault(f\["serie"], \[]).append(f\["folio"])

&#x20;           concentrado\[etiqueta] = concentrado\["Serie"].map(lambda serie: " | ".join(por\_serie.get(serie, \[])))

&#x20;       st.dataframe(tabla\_visible(concentrado),hide\_index=True,use\_container\_width=True,column\_config=config\_tabla(tabla\_visible(concentrado)))

&#x20;       if not concentrado.empty:

&#x20;           series\_detalle = detalle\["serie"].tolist()

&#x20;           if st.session\_state.get("unidad\_detalle") not in series\_detalle:

&#x20;               st.session\_state.pop("unidad\_detalle", None)

&#x20;           serie\_elegida = st.selectbox("Unidad para consultar", series\_detalle, key="unidad\_detalle")

&#x20;           st.code(serie\_elegida, language=None)

&#x20;           if consulta\_general:

&#x20;               def abrir\_asig():

&#x20;                   st.session\_state\["gestion\_asig\_busqueda"] = serie\_elegida

&#x20;                   st.session\_state\["modulo"] = "Gestión ASIG"

&#x20;               st.button("Abrir gestión ASIG", on\_click=abrir\_asig)

&#x20;           if puede\_capturar:

&#x20;               def abrir\_checklist():

&#x20;                   st.session\_state\["serie\_para\_abrir"] = serie\_elegida

&#x20;                   st.session\_state.pop("busqueda\_serie", None)

&#x20;                   st.session\_state\["modulo"] = "Capturar checklist"

&#x20;               st.button("Abrir checklist", on\_click=abrir\_checklist)

&#x20;       if not concentrado.empty:

&#x20;           st.download\_button("Descargar detalle Excel",excel\_concentrado(concentrado),"Dashboard\_Casanova.xlsx",mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

&#x20;       pendientes\_excel = \[{k:v for k,v in fila.items() if k != "id"} for fila in pendientes\_base if fila\["id"] in set(detalle\["id"]) and (doc == "Todos" or fila\["Pendiente"] == doc) and (not filtro or filtro\[0] != "antiguedad" or fila\["Rango"] == filtro\[1]\[0]) and (not filtro or filtro\[0] != "documento" or fila\["Pendiente"] == filtro\[1]\[0])]

&#x20;       if pendientes\_excel:

&#x20;           if filtro and filtro\[0] in ("antiguedad", "documento"):

&#x20;               st.dataframe(pd.DataFrame(pendientes\_excel)\[\["Serie", "Placa", "Pendiente", "Días de pendiente"]], hide\_index=True, use\_container\_width=True)

&#x20;           st.download\_button("Descargar pendientes Excel", excel\_concentrado(pd.DataFrame(pendientes\_excel)), "Pendientes\_Casanova.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

&#x20;       st.divider()

&#x20;       def estilo(fig, altura=190):

&#x20;           fig.update\_layout(height=altura, margin=dict(l=8,r=12,t=12,b=8) if not any(getattr(t,"orientation",None)=="h" for t in fig.data) else dict(l=16,r=24,t=32,b=38), font=dict(size=16, color="#111111", family="Montserrat, Century Gothic, Arial, sans-serif"), paper\_bgcolor="rgba(0,0,0,0)", plot\_bgcolor="rgba(0,0,0,0)", legend\_title\_text="")

&#x20;           return fig

&#x20;       def seleccion(fig, key, destino, altura=190):

&#x20;           def al\_seleccionar():

&#x20;               evento = st.session\_state.get(key, {})

&#x20;               puntos = evento.get("selection", {}).get("points", \[])

&#x20;               if puntos:

&#x20;                   datos = puntos\[-1].get("customdata")

&#x20;                   if datos is not None and len(datos):

&#x20;                       aplicar\_seleccion(destino, datos)

&#x20;               elif st.session\_state.get("dash\_filtro", (None,))\[0] == destino:

&#x20;                   aplicar\_seleccion()

&#x20;           return st.plotly\_chart(estilo(fig, altura), theme=None, use\_container\_width=True, config={"displayModeBar":False},

&#x20;                                  key=key, on\_select=al\_seleccionar, selection\_mode="points")

&#x20;       a,b = st.columns(2)

&#x20;       with a:

&#x20;           st.markdown("\*\*Situación documental\*\*")

&#x20;           conteo = ult\["Resultado"].value\_counts().rename\_axis("Resultado").reset\_index(name="Unidades")

&#x20;           fig = px.pie(conteo, names="Resultado", values="Unidades", hole=.68, color="Resultado", color\_discrete\_map=colores)

&#x20;           fig.update\_traces(textinfo="none", marker=dict(line=dict(color="#FFFFFF", width=2)))

&#x20;           fig.add\_annotation(text=f"<b>{n:,}</b><br><span style='font-size:12px'>Unidades</span>", x=.5,y=.5,showarrow=False,font\_size=28)

&#x20;           fig.update\_layout(showlegend=False)

&#x20;           st.plotly\_chart(estilo(fig), theme=None, use\_container\_width=True, config={"displayModeBar":False})

&#x20;           botones\_general = st.columns(len(conteo))

&#x20;           for boton, estado, cantidad in zip(botones\_general, conteo\["Resultado"], conteo\["Unidades"]):

&#x20;               boton.button(f"{estado}: {cantidad}", key=f"general\_{estado}", use\_container\_width=True,

&#x20;                         on\_click=aplicar\_seleccion, args=("general", (estado,)), type="primary" if filtro == ("general", (estado,)) else "secondary")

&#x20;       with b:

&#x20;           st.markdown("\*\*Avance acumulado de unidades\*\*")

&#x20;           primera = historial\_visible\[historial\_visible\["serie"].isin(ult\["serie"])].dropna(subset=\["Fecha de revisión"]).sort\_values("Fecha de revisión").drop\_duplicates("serie")

&#x20;           avance = primera.groupby(primera\["Fecha de revisión"].dt.normalize()).size().cumsum().rename("Unidades").reset\_index()

&#x20;           fig = go.Figure()

&#x20;           if not avance.empty:

&#x20;               fechas = avance\["Fecha de revisión"].dt.strftime("%d/%m/%Y").tolist()

&#x20;               cantidades = avance\["Unidades"].tolist()

&#x20;               fig.add\_trace(go.Scatter(x=fechas, y=cantidades, mode="markers+text" if len(fechas)==1 else "lines+markers+text", text=cantidades, textposition="top center", marker=dict(size=10,color="#004876"), line=dict(color="#004876",width=3), fill="tozeroy" if len(fechas)>1 else None, fillcolor="rgba(0,72,118,0.13)", hovertemplate="%{x}: %{y} unidades<extra></extra>"))

&#x20;               fig.update\_yaxes(range=\[0,max(cantidades)\*1.2+1],dtick=max(1,int(max(cantidades)/5)),tickformat="d")

&#x20;               fig.update\_xaxes(type="category",nticks=5,showgrid=False,tickfont=dict(size=12), range=\[-.35, max(.35,len(fechas)-.65)], automargin=True)

&#x20;           fig = estilo(fig,230)

&#x20;           fig.update\_layout(margin=dict(l=48,r=48,t=25,b=48))

&#x20;           st.plotly\_chart(fig,theme=None,use\_container\_width=True,config={"displayModeBar":False})

&#x20;       st.markdown("### Seguimiento ASIG")

&#x20;       cols = st.columns(3)

&#x20;       for col, etiqueta, valor, cantidad in zip(cols,\["ASIG abiertos","ASIG concluidos","Pendientes sin ASIG vinculado"],\["Abiertos","Concluidos","Sin vínculo"],\[len(abiertos\_asig),len(concluidos\_asig),len(sin\_asig)]):

&#x20;           col.metric(etiqueta,cantidad)

&#x20;           col.button("Ver unidades",key="asig\_dash\_"+valor,on\_click=aplicar\_seleccion,args=("asig",(valor,)),type="primary" if filtro==("asig",(valor,)) else "secondary",use\_container\_width=True)

&#x20;       st.caption("Folios actuales de las unidades filtradas. Los conceptos libres del Excel no se consideran vínculos documentales confirmados.")

&#x20;       st.markdown("### Cumplimiento por documento")

&#x20;       st.caption("Pulsa los botones debajo de cada dona o selecciona una barra para actualizar el detalle superior.")

&#x20;       for inicio in range(0,len(activos),4):

&#x20;           cols = st.columns(4)

&#x20;           for col,r in zip(cols,activos\[inicio:inicio+4]):

&#x20;               with col:

&#x20;                   nombre = nombres\[r\["id"]]

&#x20;                   g = largo\[largo\["Requisito"] == nombre]\["Respuesta"].value\_counts()

&#x20;                   si=int(g.get("SÍ",0)); no=int(g.get("NO",0)); na=int(g.get("NO APLICA",0)); hist=n-si-no-na

&#x20;                   pct=f"{si/(n-na):.0%}" if n>na else "N/A"

&#x20;                   st.markdown(f"\*\*{nombre}\*\*")

&#x20;                   fig=go.Figure(go.Pie(labels=\["SÍ","NO","NO APLICA","Histórico"],values=\[si,no,na,hist],hole=.72,marker\_colors=\[colores\["SÍ"],colores\["NO"],colores\["NO APLICA"],colores\["SIN REVISAR"]],textinfo="none",sort=False))

&#x20;                   fig.add\_annotation(text=f"<b>{pct}</b>",x=.5,y=.5,showarrow=False,font\_size=30)

&#x20;                   fig.update\_layout(showlegend=False)

&#x20;                   fig.update\_traces(marker=dict(line=dict(color="#FFFFFF", width=2)))

&#x20;                   fig = estilo(fig,150)

&#x20;                   fig.update\_layout(margin=dict(l=4,r=4,t=4,b=4), paper\_bgcolor="rgba(0,0,0,0)", plot\_bgcolor="rgba(0,0,0,0)")

&#x20;                   st.plotly\_chart(fig,theme=None,use\_container\_width=True,key=f"doc\_{r\['id']}",config={"displayModeBar":False})

&#x20;                   if hist: st.caption(f"Histórico: {hist:,}")

&#x20;                   estados\_doc = \["SÍ", "NO"] + (\["NO APLICA"] if permite\_no\_aplica(nombre) else \[])

&#x20;                   botones = st.columns(len(estados\_doc))

&#x20;                   for boton, estado, cantidad in zip(botones, estados\_doc, \[si,no,na]):

&#x20;                       boton.button(f"{'N/A' if estado == 'NO APLICA' else estado}: {cantidad}", use\_container\_width=True, key=f"doc\_sel\_{r\['id']}\_{estado}",

&#x20;                                    on\_click=aplicar\_seleccion, args=("documento", (nombre,estado)), type="primary" if filtro == ("documento", (nombre,estado)) else "secondary")

&#x20;       st.markdown("### Comparativo por sucursal")

&#x20;       resumen=ult.groupby(\["Sucursal","Resultado"]).size().reset\_index(name="Unidades")

&#x20;       fig=px.bar(resumen,y="Sucursal",x="Unidades",orientation="h",color="Resultado",color\_discrete\_map=colores,text="Unidades",custom\_data=\["Sucursal","Resultado"])

&#x20;       fig.update\_traces(textposition="inside", textfont=dict(size=24), insidetextanchor="middle")

&#x20;       for tr in fig.data:

&#x20;           tr.textfont.color = "white" if tr.name == "Completo" else "#213769"

&#x20;       fig.update\_layout(uniformtext\_minsize=20, uniformtext\_mode="show")

&#x20;       fig.update\_layout(barmode="stack", legend=dict(orientation="h", y=1.02, yanchor="bottom", x=0, font=dict(size=13)))

&#x20;       fig.update\_xaxes(title=None, tickformat="d", dtick=1, tickfont=dict(size=15), automargin=True)

&#x20;       fig.update\_yaxes(title=None, automargin=True, tickfont=dict(size=16))

&#x20;       seleccion(fig,f"dash\_barras\_{st.session\_state.get('dash\_reset',0)}","sucursal", altura=max(210, 40\*resumen\["Sucursal"].nunique()+100))

&#x20;       with st.expander("Principales pendientes documentales"):

&#x20;           ranking = largo\[largo\["Respuesta"].eq("NO")].groupby("Requisito").size().sort\_values(ascending=False)

&#x20;           if ranking.empty:

&#x20;               st.info("Sin pendientes documentales.")

&#x20;           for nombre, cantidad in ranking.items():

&#x20;               a,b = st.columns(\[7,2], vertical\_alignment="center")

&#x20;               a.markdown(f"\*\*{nombre} · {cantidad:,}\*\*")

&#x20;               a.markdown(f'<div style="height:9px;background:#D2DCEB;border-radius:5px"><div style="height:9px;width:{100\*cantidad/ranking.max():.2f}%;background:#FFB700;border-radius:5px"></div></div>', unsafe\_allow\_html=True)

&#x20;               b.button("Ver unidades", key=f"ranking\_{nombre}", use\_container\_width=True, on\_click=aplicar\_seleccion, args=("documento", (nombre,"NO")), type="primary" if filtro == ("documento", (nombre,"NO")) else "secondary")

&#x20;       with st.expander("Antigüedad de pendientes"):

&#x20;           st.caption("Pendientes documentales, no unidades únicas. Antigüedad según historial autorizado visible.")

&#x20;           cols = st.columns(4)

&#x20;           for col, rango in zip(cols, rangos):

&#x20;               filas = \[f for f in pendientes\_base if f\["Rango"] == rango]

&#x20;               with col:

&#x20;                   st.markdown(f"\*\*{rango}\*\*")

&#x20;                   st.markdown(f"<span style='font-size:26px;font-weight:700;color:#213769'>{len(filas):,}</span> <span style='font-size:13px'>pendientes</span>", unsafe\_allow\_html=True)

&#x20;                   st.caption(f"{len({f\['id'] for f in filas})} unidades")

&#x20;                   st.button("Ver unidades", key=f"edad\_{rango}", use\_container\_width=True, disabled=not filas, on\_click=aplicar\_seleccion, args=("antiguedad", (rango,)), type="primary" if filtro == ("antiguedad", (rango,)) else "secondary")

&#x20;           sin\_fecha = sum(f\["Rango"] == "Sin fecha" for f in pendientes\_base)

&#x20;           if sin\_fecha: st.caption(f"Pendientes sin fecha: {sin\_fecha}")

&#x20;   except Exception:

&#x20;       st.error("No fue posible cargar el dashboard. Verifica la conexión y las versiones de Streamlit y Plotly.")



\# =====================================

\# CARGA DE ASIG

\# =====================================



elif modulo == "Gestión ASIG" and consulta\_general:

&#x20;   st.subheader("Gestión de ASIG")

&#x20;   try:

&#x20;       base = cargar\_base()

&#x20;       texto = normalizar\_serie(st.text\_input("Serie completa o últimos 9 caracteres", key="gestion\_asig\_busqueda"))

&#x20;       if len(texto) >= 9:

&#x20;           encontrados = base\[base\["Serie"].str.endswith(texto) if len(texto)==9 else base\["Serie"].eq(texto)]

&#x20;           if encontrados.empty:

&#x20;               st.warning("Unidad no encontrada.")

&#x20;           else:

&#x20;               serie = st.selectbox("Unidad", encontrados\["Serie"].unique().tolist())

&#x20;               panel\_asig(serie, True, "gestion")

&#x20;   except Exception:

&#x20;       st.error("No fue posible consultar o guardar los ASIG.")



elif modulo == "Carga de ASIG" and consulta\_general:



&#x20;   st.subheader("📂 Actualización de folios ASIG")



&#x20;   st.info(

&#x20;       "El Excel debe contener Serie del Vehículo, "

&#x20;       "Folio, Estado de atención, Conceptos y Fecha de creación."

&#x20;   )



&#x20;   archivo = st.file\_uploader(

&#x20;       "Selecciona el archivo Excel",

&#x20;       type=\["xlsx"]

&#x20;   )



&#x20;   if archivo:



&#x20;       try:



&#x20;           df = pd.read\_excel(

&#x20;               archivo,

&#x20;               dtype=str

&#x20;           ).fillna("")



&#x20;           df.columns = \[

&#x20;               normalizar\_texto(c)

&#x20;               for c in df.columns

&#x20;           ]



&#x20;           columnas = \[

&#x20;               "serie del vehiculo",

&#x20;               "folio",

&#x20;               "estado de atencion",

&#x20;               "conceptos",

&#x20;               "fecha de creacion"

&#x20;           ]



&#x20;           faltantes = \[

&#x20;               c for c in columnas

&#x20;               if c not in df.columns

&#x20;           ]



&#x20;           if faltantes:

&#x20;               st.error(

&#x20;                   "Columnas faltantes: "

&#x20;                   + ", ".join(faltantes)

&#x20;               )

&#x20;               st.stop()



&#x20;           df = df\[columnas].copy()



&#x20;           df.columns = \[

&#x20;               "serie",

&#x20;               "folio",

&#x20;               "estado\_atencion",

&#x20;               "conceptos",

&#x20;               "fecha\_creacion"

&#x20;           ]



&#x20;           df\["serie"] = df\["serie"].apply(

&#x20;               normalizar\_serie

&#x20;           )



&#x20;           df\["folio"] = (

&#x20;               df\["folio"].str.strip().str.upper()

&#x20;           )



&#x20;           df\["estado\_atencion"] = (

&#x20;               df\["estado\_atencion"].str.strip()

&#x20;           )



&#x20;           df = df\[

&#x20;               (df\["serie"] != "") \&

&#x20;               (df\["folio"] != "") \&

&#x20;               (df\["estado\_atencion"] != "")

&#x20;           ]



&#x20;           df = df.drop\_duplicates(

&#x20;               subset=\["serie", "folio"],

&#x20;               keep="last"

&#x20;           )



&#x20;           fechas\_originales = df\["fecha\_creacion"].copy()

&#x20;           df\["fecha\_creacion"] = fechas\_originales.apply(interpretar\_fecha)

&#x20;           invalidas = fechas\_originales.astype(str).str.strip().ne("") \& df\["fecha\_creacion"].isna()

&#x20;           df\["conceptos"] = df\["conceptos"].str.strip()

&#x20;           st.metric("Folios válidos", len(df))

&#x20;           st.caption(f"Folios sin fecha de creación: {df\['fecha\_creacion'].isna().sum():,}")

&#x20;           if invalidas.any():

&#x20;               st.error(f"Hay {invalidas.sum():,} fechas no reconocidas. Corrige el Excel antes de cargarlo.")

&#x20;               st.dataframe(df.loc\[invalidas, \["serie", "folio"]].assign(fecha\_original=fechas\_originales\[invalidas]), hide\_index=True)

&#x20;               st.stop()

&#x20;           if df.empty:

&#x20;               st.warning("No hay folios válidos para cargar.")

&#x20;               st.stop()



&#x20;           st.caption(f"Vista previa: {min(100, len(df)):,} de {len(df):,} folios.")

&#x20;           st.dataframe(

&#x20;               df.head(100).assign(fecha\_creacion=lambda d: d\["fecha\_creacion"].map(fecha\_asig)),

&#x20;               hide\_index=True

&#x20;           )



&#x20;           if st.button("💾 Actualizar folios en Supabase"):



&#x20;               abiertos = {normalizar\_texto(e) for e in ESTADOS\_PERMITIDOS}

&#x20;               cerrados = {normalizar\_texto(e) for e in \["Orden de Servicio Cerrada por el gestor", "Orden de Servicio Cancelada"]}

&#x20;               desconocidos = df\[\~df\["estado\_atencion"].map(normalizar\_texto).isin(abiertos | cerrados)]

&#x20;               if not desconocidos.empty:

&#x20;                   st.error("Estados desconocidos: " + ", ".join(desconocidos\["estado\_atencion"].unique()))

&#x20;                   st.stop()

&#x20;               registros = df.to\_dict("records")

&#x20;               for r in registros:

&#x20;                   r\["situacion"] = "Abierto" if normalizar\_texto(r\["estado\_atencion"]) in abiertos else "Concluido"



&#x20;               for r in registros:

&#x20;                   r\["fecha\_actualizacion"] = (

&#x20;                       datetime.now().astimezone().isoformat()

&#x20;                   )



&#x20;               progreso = st.progress(0)



&#x20;               for inicio in range(

&#x20;                   0, len(registros), 500

&#x20;               ):



&#x20;                   bloque = registros\[

&#x20;                       inicio:inicio + 500

&#x20;                   ]



&#x20;                   db.table(

&#x20;                       "atenciones\_vehiculo"

&#x20;                   ).upsert(

&#x20;                       bloque,

&#x20;                       on\_conflict="serie,folio", default\_to\_null=False

&#x20;                   ).execute()



&#x20;                   progreso.progress(

&#x20;                       min(

&#x20;                           (inicio + len(bloque))

&#x20;                           / len(registros),

&#x20;                           1.0

&#x20;                       )

&#x20;                   )



&#x20;               st.success(

&#x20;                   f"{len(registros):,} folios actualizados."

&#x20;               )



&#x20;       except Exception:

&#x20;           st.error(

&#x20;               "No se completó la carga. "

&#x20;               "Algunos bloques podrían haberse guardado."

&#x20;           )



\# =====================================

\# ADMINISTRACIÓN

\# =====================================



elif modulo == "Administración" and es\_maestro:



&#x20;   st.subheader("⚙️ Administración")



&#x20;   if es\_maestro:

&#x20;       tab1, tab2 = st.tabs(\["Usuarios", "Requisitos"])

&#x20;   else:

&#x20;       tab2 = st.container()



&#x20;   if es\_maestro:

&#x20;       with tab1:

&#x20;           try:

&#x20;               privado = administrador\_privado()

&#x20;               usuarios = consultar\_tabla("perfiles")

&#x20;               asignaciones = privado.table("usuario\_sucursales").select("\*").execute().data

&#x20;               st.dataframe(pd.DataFrame(\[{

&#x20;                   "Nombre": u\["nombre"], "Usuario": u.get("usuario"), "Rol": u\["rol"],

&#x20;                   "Activo": u\["activo"], "Sucursales": "Todas" if u\["rol"] != "capturista" else ", ".join(mapa\_sucursales.get(a\["sucursal\_id"], str(a\["sucursal\_id"])) for a in asignaciones if a\["usuario\_id"] == u\["id"])

&#x20;               } for u in usuarios]), hide\_index=True, use\_container\_width=True)

&#x20;               if st.session\_state.pop("mensaje\_usuario", False):

&#x20;                   st.success("Cambios guardados.")

&#x20;               st.markdown("### Nuevo usuario")

&#x20;               with st.form("alta\_usuario", clear\_on\_submit=False):

&#x20;                   nombre = st.text\_input("Nombre completo")

&#x20;                   login = st.text\_input("Nombre de usuario")

&#x20;                   clave = st.text\_input("Contraseña inicial (mínimo 8 caracteres)", type="password")

&#x20;                   rol = st.selectbox("Rol", ROLES, format\_func=ETIQUETAS.get)

&#x20;                   sedes = st.multiselect("Sucursales (obligatorio para capturistas)", list(mapa\_sucursales), format\_func=mapa\_sucursales.get)

&#x20;                   alta = st.form\_submit\_button("Crear usuario")

&#x20;               if alta:

&#x20;                   login = login.strip().lower()

&#x20;                   if not nombre.strip() or not re.fullmatch(r"\[a-z0-9\_.-]+", login) or len(clave) < 8 or (rol == "capturista" and not sedes):

&#x20;                       st.warning("Completa los datos, utiliza un usuario sin espacios y una contraseña de al menos 8 caracteres.")

&#x20;                   elif any(u.get("usuario") == login for u in usuarios):

&#x20;                       st.warning("El usuario ya existe.")

&#x20;                   else:

&#x20;                       privado = administrador\_privado()

&#x20;                       nuevo = privado.auth.admin.create\_user({"email": f"{uuid.uuid4().hex}@casanova.example", "password": clave, "email\_confirm": True}).user.id

&#x20;                       try:

&#x20;                           privado.table("perfiles").upsert({"id": nuevo, "nombre": nombre.strip(), "usuario": login, "rol": rol, "activo": False}).execute()

&#x20;                           if sedes and rol == "capturista":

&#x20;                               privado.table("usuario\_sucursales").insert(\[{"usuario\_id": nuevo, "sucursal\_id": x} for x in sedes]).execute()

&#x20;                           privado.table("perfiles").update({"activo": True}).eq("id", nuevo).execute()

&#x20;                       except Exception:

&#x20;                           privado.table("perfiles").update({"activo": False}).eq("id", nuevo).execute()

&#x20;                           st.error("Alta incompleta. Revisa la cuenta en Supabase antes de reintentar.")

&#x20;                           st.stop()

&#x20;                       st.session\_state.mensaje\_usuario = True

&#x20;                       st.rerun()

&#x20;               if usuarios:

&#x20;                   st.markdown("### Editar usuario")

&#x20;                   mapa = {u\["id"]: u for u in usuarios}

&#x20;                   elegido = st.selectbox("Seleccionar cuenta", list(mapa), format\_func=lambda x: f'{mapa\[x]\["nombre"]} | {mapa\[x].get("usuario")}')

&#x20;                   u = mapa\[elegido]

&#x20;                   actuales = \[a\["sucursal\_id"] for a in asignaciones if a\["usuario\_id"] == elegido and a\["sucursal\_id"] in mapa\_sucursales]

&#x20;                   with st.form(f"editar\_usuario\_{elegido}"):

&#x20;                       nombre = st.text\_input("Nombre", value=u\["nombre"])

&#x20;                       login = st.text\_input("Usuario", value=u.get("usuario") or "")

&#x20;                       rol = st.selectbox("Rol", ROLES, index=ROLES.index(u\["rol"]), format\_func=ETIQUETAS.get)

&#x20;                       activo = st.checkbox("Cuenta activa", value=u\["activo"])

&#x20;                       sedes = st.multiselect("Sucursales", list(mapa\_sucursales), default=actuales, format\_func=mapa\_sucursales.get)

&#x20;                       clave = st.text\_input("Nueva contraseña (dejar vacío para conservar)", type="password")

&#x20;                       guardar = st.form\_submit\_button("Guardar usuario")

&#x20;                   if guardar:

&#x20;                       login = login.strip().lower()

&#x20;                       if not nombre.strip() or not re.fullmatch(r"\[a-z0-9\_.-]+", login) or (clave and len(clave)<8) or (rol == "capturista" and not sedes):

&#x20;                           st.warning("Revisa los datos y la longitud de la contraseña (8 caracteres).")

&#x20;                       elif elegido == usuario\_id and (not activo or rol != "maestro"):

&#x20;                           st.warning("No puedes desactivar ni quitar tu propio rol de administrador.")

&#x20;                       elif any(x\["id"] != elegido and x.get("usuario") == login for x in usuarios):

&#x20;                           st.warning("El nombre de usuario ya existe.")

&#x20;                       else:

&#x20;                           privado = administrador\_privado()

&#x20;                           cambios = {}

&#x20;                           if clave: cambios\["password"] = clave

&#x20;                           if cambios: privado.auth.admin.update\_user\_by\_id(elegido, cambios)

&#x20;                           if elegido != usuario\_id:

&#x20;                               privado.table("perfiles").update({"activo": False}).eq("id", elegido).execute()

&#x20;                           privado.table("usuario\_sucursales").delete().eq("usuario\_id", elegido).execute()

&#x20;                           if rol == "capturista" and sedes:

&#x20;                               privado.table("usuario\_sucursales").insert(\[{"usuario\_id": elegido, "sucursal\_id": x} for x in sedes]).execute()

&#x20;                           privado.table("perfiles").update({"nombre": nombre.strip(), "usuario": login, "rol": rol, "activo": activo}).eq("id", elegido).execute()

&#x20;                           st.session\_state.mensaje\_usuario = True

&#x20;                           st.rerun()

&#x20;           except Exception as error:

&#x20;               codigo = getattr(error, "code", None)

&#x20;               estado = getattr(error, "status", None)

&#x20;               st.error("No se completó la operación de usuarios. Revisa Secrets y los datos antes de reintentar.")

&#x20;               st.caption(f"Diagnóstico: {type(error).\_\_name\_\_} | código: {codigo or 'no disponible'} | estado: {estado or 'no disponible'}")



&#x20;   with tab2:



&#x20;       try:



&#x20;           requisitos = (

&#x20;               db.table("checklist\_requisitos")

&#x20;               .select("\*")

&#x20;               .order("orden")

&#x20;               .execute()

&#x20;               .data

&#x20;           )



&#x20;           st.dataframe(

&#x20;               pd.DataFrame(requisitos),

&#x20;               hide\_index=True

&#x20;           )



&#x20;           if requisitos:



&#x20;               mapa = {

&#x20;                   r\["id"]: r

&#x20;                   for r in requisitos

&#x20;               }



&#x20;               elegido = st.selectbox(

&#x20;                   "Seleccionar requisito",

&#x20;                   list(mapa.keys()),

&#x20;                   format\_func=lambda x: (

&#x20;                       mapa\[x]\["requisito"]

&#x20;                   )

&#x20;               )



&#x20;               actual = mapa\[elegido]



&#x20;               with st.form(

&#x20;                   f"editar\_requisito\_{elegido}"

&#x20;               ):



&#x20;                   activo = st.checkbox(

&#x20;                       "Requisito activo",

&#x20;                       value=bool(actual\["activo"])

&#x20;                   )



&#x20;                   orden = st.number\_input(

&#x20;                       "Orden",

&#x20;                       min\_value=1,

&#x20;                       value=int(actual\["orden"])

&#x20;                   )



&#x20;                   guardar = st.form\_submit\_button(

&#x20;                       "Guardar cambios"

&#x20;                   )



&#x20;               if guardar:



&#x20;                   db.table(

&#x20;                       "checklist\_requisitos"

&#x20;                   ).update({

&#x20;                       "activo": activo,

&#x20;                       "orden": int(orden)

&#x20;                   }).eq(

&#x20;                       "id", elegido

&#x20;                   ).execute()



&#x20;                   st.rerun()



&#x20;           st.markdown("### Agregar requisito")



&#x20;           with st.form("nuevo\_requisito"):



&#x20;               categoria = st.text\_input("Categoría")

&#x20;               requisito = st.text\_input("Requisito")

&#x20;               requiere\_fecha = st.checkbox(

&#x20;                   "Solicitar fecha"

&#x20;               )

&#x20;               nombre\_fecha = st.text\_input(

&#x20;                   "Nombre del campo de fecha"

&#x20;               )



&#x20;               orden = st.number\_input(

&#x20;                   "Orden del nuevo requisito",

&#x20;                   min\_value=1,

&#x20;                   value=8

&#x20;               )



&#x20;               agregar = st.form\_submit\_button(

&#x20;                   "Agregar requisito"

&#x20;               )



&#x20;           if agregar:



&#x20;               if not categoria.strip() or not requisito.strip():

&#x20;                   st.warning(

&#x20;                       "Completa la categoría y el requisito."

&#x20;                   )



&#x20;               elif requiere\_fecha and not nombre\_fecha.strip():

&#x20;                   st.warning("Indica el nombre de la fecha.")



&#x20;               elif any(

&#x20;                   normalizar\_texto(r\["requisito"])

&#x20;                   == normalizar\_texto(requisito)

&#x20;                   for r in requisitos

&#x20;               ):

&#x20;                   st.warning("El requisito ya existe.")



&#x20;               else:



&#x20;                   db.table(

&#x20;                       "checklist\_requisitos"

&#x20;                   ).insert({

&#x20;                       "categoria": categoria.upper(),

&#x20;                       "requisito": requisito.upper(),

&#x20;                       "requiere\_fecha": requiere\_fecha,

&#x20;                       "nombre\_campo\_fecha": (

&#x20;                           nombre\_fecha.upper()

&#x20;                           if requiere\_fecha else None

&#x20;                       ),

&#x20;                       "activo": True,

&#x20;                       "orden": int(orden)

&#x20;                   }).execute()



&#x20;                   st.rerun()



&#x20;       except Exception:

&#x20;           st.error(

&#x20;               "No fue posible administrar los requisitos."

&#x20;           )





elif modulo == "Mi contraseña":

&#x20;   st.subheader("Cambiar mi contraseña")

&#x20;   with st.form("cambiar\_clave"):

&#x20;       anterior = st.text\_input("Contraseña actual", type="password")

&#x20;       nueva = st.text\_input("Nueva contraseña (mínimo 8 caracteres)", type="password")

&#x20;       confirmar = st.text\_input("Confirmar nueva contraseña", type="password")

&#x20;       cambiar = st.form\_submit\_button("Cambiar contraseña")

&#x20;   if cambiar:

&#x20;       if len(nueva) < 8 or nueva != confirmar:

&#x20;           st.warning("La contraseña debe tener al menos 8 caracteres y coincidir con la confirmación.")

&#x20;       else:

&#x20;           try:

&#x20;               correo = db.auth.get\_user().user.email

&#x20;               db.auth.sign\_in\_with\_password({"email": correo, "password": anterior})

&#x20;               db.auth.update\_user({"password": nueva})

&#x20;               st.success("Contraseña actualizada.")

&#x20;           except Exception:

&#x20;               st.error("No se pudo cambiar la contraseña. Verifica la contraseña actual.")


#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""La Tour de Cendre : démo de la vue à la première personne, en pixel art.

Chaque caractère « ▀ » affiche deux pixels : couleur du texte en haut, du fond en bas.
Touches : ▶ ou Entrée image suivante · ◀ image précédente · c couleurs · q quitter.
"""
import base64
import os
import sys
import termios
import tty
import zlib

L, H = 55, 28
IMAGES = [
    ('Couloir de la crypte',
        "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"
        "C5ZvPU4josIcHrN/zhJXfw=="),
    ('Galerie de la grotte',
        "eNptWElzXNd53VgmKZAmAXT3m+/07hvum6eeJ0wECAIgSAIkQBISLXGwZJGSLCqSrMj2JlVJfkFS+QOpVOk3eOVt"
        "VvkD2aQqS2+zy3lwZZGyql51NdD97jv3fN8537n99dnkb86nn5+MHm+lt/ve4UR9sFfOS6k8Oi795UBRYo4zcXvg"
        "x55j24agZhTwKnXziEc+cZnp2BoneurZme8kIQ2Vm6feIPea7PI7AY0DWsV8WnrTyp+UXqI4FcRyDJtYhDvbfX9e"
        "uo7Vw9cOptHOMMTjtvr+JHeVtCU3fW6+ezz59snsmyezL07HF3vlTt/fHfipYlhqY6DGVeALC+ts1F6muOB24FFf"
        "UqVEFLkqYKHX4uTUcLnFmNUzdSKFDCWl1t44ymIRhywJWRGLOnUBclZ5VcyywDGMrmXrDjE9ZtbKqUKSh+Rgqo7n"
        "8awQdcwAD2t6wpLM/M2j8Tfn0++ezoHz9fHwYJYcLtIikaPSXzRhlYg6EVh8XHpNEYQBFy5xOCGcyEC4Hjdt3QIr"
        "zDEZ0RzLcoWBnXjS9j1KDGxA+lwFPI1lEnvYl8usWSlLRQytY+od29J0vesSvQzJNBenm+nBONhuZOI72DgjuqCG"
        "x4y3D4ZfPR6DzN8+W3zxeHqyXe5Okyb3UOtZHRQRw5t+7tWZlB6jLvUCAVRMUJDW0Xq6qa111g1iE8mpy5y/gA8l"
        "D6ROicaYziiIBloWKWwhi/hm3088lLrr2Lqhd01LsywNld0dBhe7xVYldhpX4lZHAweRtAcp/+Re8/nD4buzCch8"
        "dz5/vFvfnqbjOkwjseiHQNgkAjSWMQc3AGZTm3HHdKwba2vrtg0kNJCmdEGgZmroE0aMpExkFPhJyH2Xh9JWihQF"
        "iSNLsDpx+6lAmwEAdmmammnpjNl5yNBsAHm6EU8z5lEt5EZLb+HujcLXR/Vn9wdfno5QbuA832tmfQWQqGw/kyBz"
        "XvvDhFUQELUs5tiM4CPXY7pl6I6FkhiXJbZ8T3fFumnysmR1zeqGDCd0MHSq2s5yWpY0UpESVSyaVCwbX7iUEwPS"
        "w5YDnx4vko/u1mfbGcSbeVajyEblHk3Vw2X8/E75yVHz2f3+FycjaPz7i8Wr41GRyjxuRRGHfF4H2MtW4+2PQ7SW"
        "zcEj1mRRyNGWl00jNNe1BdOk1IPQCEM2mtDJ3KwaLcmsum8VpV1WYjR2PNkU/rDwoKAYGvTFvJK5opyaeAq68Xw7"
        "P5opiGgQ07vj8Nnt/JN7/bcPh988mb46qD497qPiX59Nvn82/+7ZYnMUS0ld4UjXSQNyd6LgDPeXyeEyQ/kAktha"
        "2/C2CQK7hN7q9W5p2s1eb1U3NM8zosSIYlNFWhBqgeoQsmaaVpKIqNVdmbhZSEHCIBUbjV9GbJS7y9rfGQTgYZrx"
        "WpGjWfTRfoUO/O2zOSCBvYvb+cf75af3GpAJzD98sHhzMkG50W6G0ePcHsRse9AWfW8Sh5FnodzSgYIJtMMYpHFj"
        "dfXK1WtXr71/beX6tZWVq++v4M3KrdXrq2tXV1ZWNW2dELsZ0Cz1swgC9HzmuQQI4Ycwt0Xloe2HmZjkoonZ4TR6"
        "vl/Bc759CmOc4s2vj/to1Kc72Uf7JRSEzryU+fx4EcN+hbBtx+TCKVsaGBo+jwVIlsJGT8IBsQc0/c31zpVr7//s"
        "Z+/99QXw0FeHUqcZWHEiigyCihSHcw4Svtl4sF9UPPEJ4MGawCHk8+v7g68eT2Dg4O3Te31gO56pR5vJxe3s47sl"
        "6v6b09GrwxpfO9+rp02ILcOiMTVCvx0cWDwIBPd4kIQkTXUpTd+/2elcff+nQV7/xS9udruaH5hp3uOCeoJECqqH"
        "zoAKskW58YgsIA+XCXry2e3i9VEf4w8EAiE4fHFQPdvJ7s3UJZnpL+/gC/Xrw/r5XvH9xfxX90eLgYJAQr+dFwUs"
        "SBJUKo49oXwjVHYcw1ugl1u6fuXatZ8Eiep3Oe8BpAJ9yl1u0jzjeQYvlS5ZVi4cW4Xi0VaGefdst/j4oH7zYAiE"
        "Xz0af34yBGkv7pZPt9MH8+jsksmP9otfHbUIAfVvLxZvT8aLQQSQkHmVuMCJgaiA0OduEplBSNOEFznQwi2v31r9"
        "SZAtjZ7Pt/eKx+dqY8Pf2XWHAzkcqEED55mVXuCROPE/P518dTa92C1fHTVfnI4gYVyo6ZsHA5AGbI9A43b6fC9/"
        "eVC1LbqM8AovuthvRlUAkPBw5IQyFtC7kNQLXS4Zj5WVpHacAEOXi+u3bv0Vwp+/d3Xl2mqHzTbC0yfDH/4uvHso"
        "pnPWb0GGsS+Ek4eYUWaUBPvz9OvzGXzy1VEflILJy3IP4Y0A+eFeDoQo+tlm/GgZAeHJIgKNL4/6kAmGL5bCljFu"
        "MMQ9SeqEK+WGoVBpwMqSlwUMBzivr/5/Jt+78vOb3Ws8FU/fyrNXo9/9Q/Plt2LQJ3kOY8ddMDe0pW12gRNNjjWP"
        "ZvGLg+bDO9Wbh6O3J6PPHgxQa9T0xd3qw938zkA+2UrQkJD2d09nP3yw/PLRhFnd9fVbne6aQyzOHcyI4WXuguTT"
        "RELaQZ5AOESFmopurK+v3Lhx5epVuNBfjGhlrXPDL50Xfzj9zz+nf/+vO//2x+rd79yqsPPCSVPXxyxvR7qmd5KA"
        "FhGHJIEWEehgouDqLw+bV4fNi4Maun5+p/hgN0cfvvm/sQiEv3++cTBPfZ+5LgE8yuxAOnXMMeWBM4sEWjRKfFUk"
        "LIFjqy64phaYXLctKAiW2POknpfi/OXtf/+vl3/+n/3/+O/lj38qv/4DU76llB+6NPDkpbnpegflhhfNC3eU8mUl"
        "kRJHKdsb+qcbydOd/GK3vTB6zrcSAAalrfMc9/cGPmeW4A6GPhBiXivPKRQdZ3xatU7eZBIWBN+E+WiYiYx0LlOX"
        "GfqmCp26EtOJ2NwKTp4M//Ffxv/84+iffize/Z7t7M/ntWEbsFlbikASwiwMb8kMpOV28Vxg1ixKjGDZjyiMHaEI"
        "g/vJdvZkJ4PS4UtvH45+uV9hKglHs4wuvBGtSLmDUBq4dqkobi9T2XOsPJHItBjiJicIRQZBiCHrWrendx1fUCQG"
        "36VR6E6mcr50BiM+W/LhoOeK7Wna1TrMFyg0aIQMMbMwdhU3EtdsIpJ6VhE4gLdZSxALI11U8t4seryZvr7XP9/J"
        "sRFEOGp0LG3N1teZoyPcMkEAMvZRbjbKBOCZjCoXcbLb66xqvTXN6CJP6pZmUoRsxDgDqRJ0WcSEb9sutV1GfWG0"
        "lV3fHEVpxIRkttVDRVBxdAogAQ/IKdALwkRWBexxLnYGPuYRPsV1ZxTgOIMAb1/CM3urtrZGzQ6zMR8Iyu25DhQN"
        "peMCk4h/W8Own3BDW+NOm0u503PMjmkgR+iM2zbOO5IS7I5BcThQYFuIISb6FlAdHJAcA/xj+zh3IFIi8KC4oGi7"
        "aRMatbGmjgSy2fjg8MEiRhxali66Ao9DSveZnntWX5GdRi7q1scwCtOQjgo5yFxYEJZFTL23iNHhve6qY6wzu4t9"
        "Gb1VQTRQ6LsWXhHfJNPxH4CUGFIexatgpmCGywwA86UTK5EplgftkQFVRjhFZJ3mPPLaPqKOnvoO8uThJMTx8Hw7"
        "a0BUwse5C8yYj48uZTWrfBy7cNwDQnwBR79UtWMRPbM/CeeFwCkJJykEHFDKrE7AsaytXBOHKRxPgBMnnsS3Yx8q"
        "QRwmQcBatMISVBdONxQGHjpI2CTjOMIQRwd4KAgXdIo8GPtkUsA8o5Nl/HgzATz8uaw9xGAgPN9OkTc2+gEyOY4P"
        "uNpd5DLyKRZ3nW7AjUCYBY6TAVXSwa7xXDQCmir3TVyZZ1QBorXdtPGVTDK6KPiy5HfGwb15PIK/eqakPazTjxnK"
        "jeyMzifERAJE3gja46ERec4oc/eGwclGAgtC8EZGuuyBNg5B8keT8M403hyqRRMs++G8CUrFQqaFrJdJI8XlmUVg"
        "AxhqtDeJ4GyFb7aZs5Ih1yXVsB00duLqk5SOYgLA45RtNB5udEnPJRou6BR8Zr7VHuwAklqwPnhDGjIMOJheHjgQ"
        "FFChsk1EQSOC8aXYk7OtdLt2cUK/TKEuGpVaXRzZ+jFNXcMjXUlAQtvbiNabldgbyFlKxokDPNNC7I7QDDwSmuLo"
        "cLMOLbBagmHPRGngsUoY4PySZ7sIrEiasbTQikjRcGZ0VIx5G4tx4W32gztjdbsv9watzOGlO8MWJBCOY2eescy3"
        "q9AR1rq0W0LwCNQFTY4KgjQUcVbwcUrLwEK3ILQn0sLXqtDGp4r3EqENInsYOwj4pW9VikyrACaGP4EZ/RC7RuaZ"
        "uB23DCIHPYCjjcRPARJhpj2pVRFFmXCggGo+3CsBcphy/LCAcqB5oHqURjpdn3QzqdeBiQsnuEebGfLe2VZ2f652"
        "ar4sGErP7S6xe2hLyBmPG0aAZKZuexfeD5QNJrHBUOiBC9JgHdYip31lJy2BaOCW51HsYLWNEiICsLZAAdOPlwl+"
        "7cF8wXw83Yj/F+fSIs8=",
        "eNpllDmW3DAMRI/RznwRR5rIjsaRw77+YCWPYBQWSs/m60Wi+IliAdDe29VcRZXVhFlU4pclhqrOX8xwrBCzuts7"
        "OUksJiQHVsUl26FrAlhe7v3eyyye4bFWIObhahtWoZxQb2yB8wydFCaJqTcvGsLrKk6jia9VWMXKp8QJI0ZLzrWY"
        "cncFZQvh/H+JAgtyTvN40CG2wruAzBNb9aiclDkYoudH64rVPTxKZkHl22ChxWiGYrQb7W3qgY+G9bvCbYhXQ7g6"
        "3lcOoi/ijtmSzWP1XnFIcFbHgimI0BjINqZSH4URq4MyL6l+Ug3yYES5EeyI34qB1YbL5eXK4e5o0FC1EvbXkdZg"
        "vuJ0KfFfjthW1iG0RhkiGKJVsPV2LXlt38H0dblO2vZ6YJGN0MhjdeaWOtbrdf2opGUhR4AcEIk8RKZQFknFtyn5"
        "9vv7z0srvmQDgEuFO9MtUxfVb1nN8vr88/nratlZbJFa77GWnXLi3jpv7HV9fFxmXEVQlZIlGdYs17sKpyQpNWl6"
        "aCTdP512JB0QDYZtiXgGlDOZ9DtBz1YG6FDYWukB8WOHshjNZqYPddmmiRENJOctkp3TnCOV8Ga6Wyb8NM2Aqiez"
        "T0ynu/nRZN28ptO+WUg3ZvP+6+1UWn55ft5jJ1ylAfbMQZAwbbem2KbCOW8NCwxvsZma9n/U9U1lS+qIPBsrqvo+"
        "4fTs6ahcy1ldfwG12G56"),
    ('Gouffre aux abeilles',
        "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"
        "rAk5UEE4Bdunu+R/ggqvLg==",
        "eNp9VIttKzEM2yvDpLt0Wut7HaESKfsufcATkIthm/qQks3UIjO1zUTUjMta9M+tTbnt7hFWX5x6ZKjwDiE6N/eV"
        "9tIHjcsIByg8sYJrPUAr733R/YQzy7qKLcDrw2B1KMQhj/IZHZA7lWZemV51mROWfQleq0AhSndpk0TBris7hQoS"
        "beWjjYcCw38XRHqYfS/qXmOJG4pA6GrYfLo0VMdcyjVgTH/TA48qa0zexupQAglyUN+7/b8zRHUH9v39evnwPAbF"
        "yCiCqVBZPTAtmL19UDHcF/nXdQUWrpuxB6ySfOuL8oG7rqgWhWpGS0U2A6PdtRXQBtUMjsD5dZV+Th/TGhDgRmnH"
        "AB8kB7n9ZBcXYATdhW54wsRe4dPSFL8axMFI9BdMmeo/MATYbc927jAG1BzZ3SVjLbHO2egQFigz2WgskF0l9yDM"
        "yBRaGdNBTkcz5H9a327XMwDk2HeHETbNOOPphNEvp81bTTSm6D2wvifjBHsY7+G/9DCMhYGXuAfmgdancRwbp5C+"
        "pUvb9C05MP+AySkM7wW6uUMvwtbw3kMr8keL/Z5xsuvBo7ay/gdbYrtPCNP1AUNzlKrreJkjbfLqKNkopDr80/Ba"
        "7PWZUsV0pw8B7r5zCK4L93OBBz/zbfOM+9F3RKjt7bmmCnODN5j4zjLzF83yfsc="),
    ('Caverne inondée',
        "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"
        "7Yo=",
        "eNp1lNlVxDAMRVuYvxTDV2qiINqLtZkS0JPkWIHBHJI4o+unNSJYnIso73ilWGbqD6KxXVZhyYuj3CWlRTmnWtuO"
        "SZ59b1jieDMRs3lOSwKCD8x3/YWkRUkdx5yFKW89ojDaXoZihAg1g71fGChxU4yjZGsBGoMySH/GES5l01xih1Ou"
        "r/y5x+xYXwQjV0YwZcmpH9YpFt6Oq63BEnEiS6UnQlJuyo7xQV2D/Gw7TF2VK6NScSaTwn8ws/P8sPvo5deqmqTD"
        "vzG28/uc0xZUvVSZyOx4uoluQgew4wxOpKvFE6UWMZWTrxeAT0YqSczFZvSmhBapVt5xGX5xK2Amr2vIl6AafiJn"
        "7YGhmKxLWlY5h1te3kqo2Nfhh2R9qk5wDL4V5yGNVQA3RXtQ7h2Dpff0mhmmO/+qY3XOyI6q4nsYdIWF6Z42vatG"
        "cPCimtYMWHdBUe09l4X5/1gYxehGPQ7/q4Qpc2/l8AbO4N24yvs13ztj1bYk96jswaE1diVhDy5/E2nlzsmiPePS"
        "7WXPDNp/3RNKiriz3EbjHuXMdDGdbY4+Pj2LK/NAiH7//M+SDVEb7zcSzXHcGvX87L1D+/cb3r07siXvr9c/9cV4"
        "Vg=="),
    ('Salle du trésor',
        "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"),
    ('Entrée de la grotte, la nuit',
        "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"
        "KE5EDiXU2B0mgNPDnu6VBW6UFv8X7D+AJw==",
        "eNqVlEtywyAQRA8mnSVZ+jzxeXIgxHwa71JJWZUZEBgJxUl6gSyKR6OZxpdl1CWP824ubpr3r7+LTPF/uhrE88Tn"
        "IA7P3orf1vWD/2U4G8X39b5y5ehKf9Is7+t6F95e0zRNKSWoylOMefr6TMztVbJUk+FA2+9I5XVcuYptAtyZT5Wp"
        "w0z1VLwo8Jp+QIuuI2Z7+hPTNLjOfGbny+3TIkemDU2QgZnHUzJJCCkAkdiNBVZpPD59NPPR+qEhaFAEJdFa4tsN"
        "HVAr60AZosDcJJAGCFVMc3OkIRlr5vmIyiFEJ9XsnGlouuFBxT1GjpkoENO2vllacbVGuXU/YyEuYVMkL2z20yaU"
        "+hy6T/11pH1+amfhCcYYAQtJaXRXcWrVHiLWquqcV1y4h2UMp3QjC4qkmJxFuFnvT+kfX8Bu4enPfgEKBTy9BoP9"
        "xjh82FhGQ2pcOaPRelZp2gbvs10Waz0tlCfUHSmBoQS/THmaOMcqB5ky+sBsLhIMhAWULIaGCfn/pAWdC7YQfQNK"
        "zHh7"),
    ('Combat : un squelette vous barre la route',
        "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"),
]


def decoder(b64):
    return zlib.decompress(base64.b64decode("".join(b64.split())))


def lignes(image, mode):
    titre, b_rgb, b_256 = image
    if mode == "24":
        d = decoder(b_rgb)
        def px(y, x):
            i = (y * L + x) * 3
            return (d[i], d[i + 1], d[i + 2])
        def sgr(fond, c):
            return "\x1b[%d;2;%d;%d;%dm" % ((48 if fond else 38,) + c)
    else:
        d = decoder(b_256)
        def px(y, x):
            return d[y * L + x]
        def sgr(fond, c):
            return "\x1b[%d;5;%dm" % (48 if fond else 38, c)
    res = []
    for y in range(0, H, 2):
        s, fg, bg = [], None, None
        for x in range(L):
            haut, bas = px(y, x), px(y + 1, x)
            if haut == bas:
                if bg != bas:
                    s.append(sgr(True, bas))
                    bg = bas
                s.append(" ")
            else:
                if fg != haut:
                    s.append(sgr(False, haut))
                    fg = haut
                if bg != bas:
                    s.append(sgr(True, bas))
                    bg = bas
                s.append("▀")
        s.append("\x1b[0m")
        res.append("".join(s))
    return res


def degrade(mode):
    """Bande de test : lisse en 16 millions de couleurs, en marches en 256."""
    s = []
    for x in range(L):
        t = x / (L - 1.0)
        haut = (int(255 * t), int(120 * t), int(40 + 60 * (1 - t)))
        g = int(30 + 200 * t)
        bas = (g, g, g)
        if mode == "24":
            s.append("\x1b[38;2;%d;%d;%dm\x1b[48;2;%d;%d;%dm▀" % (haut + bas))
        else:
            n = lambda v: 0 if v < 48 else (1 if v < 115 else min(5, (v - 35) // 40))
            ih = 16 + 36 * n(haut[0]) + 6 * n(haut[1]) + n(haut[2])
            ib = 232 + max(0, min(23, (g - 8) // 10))
            s.append("\x1b[38;5;%dm\x1b[48;5;%dm▀" % (ih, ib))
    return "".join(s) + "\x1b[0m"


def afficher(i, mode):
    try:
        cols = os.get_terminal_size().columns
    except OSError:
        cols = L
    marge = " " * max(0, (cols - L) // 2)
    sortie = ["\x1b[H"]
    for ligne in lignes(IMAGES[i], mode):
        sortie.append(marge + ligne + "\x1b[K\r\n")
    sortie.append("\x1b[K\r\n")
    sortie.append(marge + "\x1b[1m%s\x1b[0m\x1b[K\r\n" % IMAGES[i][0])
    sortie.append(marge + "\x1b[2mImage %d / %d · couleurs : %s\x1b[0m\x1b[K\r\n" % (
        i + 1, len(IMAGES), "16 millions" if mode == "24" else "256"))
    sortie.append("\x1b[K\r\n")
    sortie.append(marge + degrade(mode) + "\x1b[K\r\n")
    sortie.append(marge + "\x1b[2mTest : ce dégradé doit être bien lisse.\x1b[0m\x1b[K\r\n")
    sortie.append("\x1b[K\r\n")
    sortie.append(marge + "▶ suivante  ◀ précédente  c couleurs  q quitter\x1b[K\r\n\x1b[J")
    sys.stdout.write("".join(sortie))
    sys.stdout.flush()


def touche():
    b = os.read(0, 16)
    if b.startswith(b"\x1b[C") or b in (b"\r", b"\n", b" ", b"d"):
        return "suivante"
    if b.startswith(b"\x1b[D") or b == b"a":
        return "precedente"
    if b in (b"c", b"C"):
        return "couleurs"
    if b in (b"q", b"Q", b"\x1b", b"\x03", b"\x04"):
        return "quitter"
    return None


def main():
    fd = sys.stdin.fileno()
    ancien = termios.tcgetattr(fd)
    i, mode = 0, "24"
    try:
        tty.setcbreak(fd)
        sys.stdout.write("\x1b[?25l\x1b[2J")
        while True:
            afficher(i, mode)
            k = touche()
            if k == "suivante":
                i = (i + 1) % len(IMAGES)
            elif k == "precedente":
                i = (i - 1) % len(IMAGES)
            elif k == "couleurs":
                mode = "256" if mode == "24" else "24"
            elif k == "quitter":
                break
    except KeyboardInterrupt:
        pass
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, ancien)
        sys.stdout.write("\x1b[0m\x1b[?25h\x1b[2J\x1b[H")
        sys.stdout.flush()


if __name__ == "__main__":
    main()

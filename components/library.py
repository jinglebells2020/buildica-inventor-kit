"""Dispatch by the unique Model file column. A repeated Order ID is not unique."""
from functools import lru_cache
from . import boards as b
from . import electronics as e


@lru_cache(None)
def build(key):
    simple = {
        "P01": b.esp32, "P02": b.oled, "P06": b.driver, "P09": b.sonar,
        "P23": e.logic_set, "P27": e.led, "P29": e.disc, "P31d": e.electrolytic
    }
    if key in simple:
        return simple[key]()
    if key in ("P08","P10","P11","P34","P35"):
        return b.sensors(key)
    if key in ("P12","P13","P14","P33"):
        return b.controls(key)
    if key in ("P20","P21","P36"):
        return b.power(key)
    if key in ("P28","P31c","P41","P23-resistor"):
        return e.axial(key)
    if key=="P23-disc":
        return e.disc(True)
    if key in ("P31a","P31b","P40"):
        return e.semiconductor(key)
    if key in ("P42","P43","P44"):
        return e.dip(key)
    if key in ("P30","P39","P45","P46"):
        return e.panel(key)
    from . import motion, wiring
    if key in ("P03","P04","P05","P24","P25","P26","P38a","P38b"):
        return motion.build(key)
    return wiring.build(key)

import re


def format_importe(importe):
                importe_formateado = re.sub (r"\.", ",",f'{importe:.2f}')
                return importe_formateado

def format_euro(importe):
    euros = format_importe(importe)+' €'
    return euros
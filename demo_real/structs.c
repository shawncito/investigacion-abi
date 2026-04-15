/*
 * structs.c - Demo real de ABI: padding, alineacion y corrupcion de datos
 *
 * Compila con:
 *   gcc -shared -fPIC -o structs.dll structs.c   (Windows / MinGW)
 *   gcc -shared -fPIC -o structs.so  structs.c   (Linux)
 */

#include <stdint.h>
#include <string.h>
#include <stddef.h>

/* ------------------------------------------------------------------ */
/*  Estructura SIN empaquetar (con padding automatico del compilador)  */
/* ------------------------------------------------------------------ */
typedef struct {
    char    flag;      /* offset 0,  size 1  */
    /* 3 bytes de padding aqui */
    int32_t value;     /* offset 4,  size 4  */
    char    id;        /* offset 8,  size 1  */
    /* 3 bytes de padding al final */
} EventoNormal;        /* sizeof = 12 */

/* ------------------------------------------------------------------ */
/*  Estructura EMPAQUETADA (sin padding, como __attribute__((packed))) */
/* ------------------------------------------------------------------ */
#pragma pack(push, 1)
typedef struct {
    char    flag;      /* offset 0, size 1 */
    int32_t value;     /* offset 1, size 4 */
    char    id;        /* offset 5, size 1 */
} EventoEmpaquetado;   /* sizeof = 6  */
#pragma pack(pop)

/* ------------------------------------------------------------------ */
/*  Funciones de relleno                                               */
/* ------------------------------------------------------------------ */
void llenar_normal(EventoNormal* e, char flag, int32_t value, char id) {
    e->flag  = flag;
    e->value = value;
    e->id    = id;
}

void llenar_empaquetado(EventoEmpaquetado* e, char flag, int32_t value, char id) {
    e->flag  = flag;
    e->value = value;
    e->id    = id;
}

/* ------------------------------------------------------------------ */
/*  Tamanos reales reportados por el compilador C                      */
/* ------------------------------------------------------------------ */
int32_t size_normal()      { return (int32_t)sizeof(EventoNormal);      }
int32_t size_empaquetado() { return (int32_t)sizeof(EventoEmpaquetado); }

/* ------------------------------------------------------------------ */
/*  Lectura CORRECTA: C sabe que es un EventoNormal                    */
/* ------------------------------------------------------------------ */
int32_t leer_value_normal(const EventoNormal* e) {
    return e->value;
}

int32_t leer_value_empaquetado(const EventoEmpaquetado* e) {
    return e->value;
}

/* ------------------------------------------------------------------ */
/*  Lectura INCORRECTA (bug ABI): recibe bytes crudos y asume         */
/*  que son un EventoNormal, aunque vengan de un EventoEmpaquetado.   */
/*  Esto produce el dato corrupto.                                     */
/* ------------------------------------------------------------------ */
int32_t leer_value_asumiendo_normal(const void* raw) {
    const EventoNormal* e = (const EventoNormal*)raw;
    return e->value;    /* lee desde offset 4, pero los datos no estan ahi */
}

/* ------------------------------------------------------------------ */
/*  INTEROPERABILIDAD: pipeline real Python -> C -> Python            */
/*  C recibe un lote de eventos, los procesa y devuelve estadisticas  */
/* ------------------------------------------------------------------ */
typedef struct {
    int32_t total_eventos;
    int32_t suma_valores;
    int32_t valor_maximo;
    int32_t eventos_activos;   /* flag == 'A' */
} ResultadoProcesamiento;

void procesar_lote(
    const EventoNormal* eventos,
    int32_t             cantidad,
    ResultadoProcesamiento* resultado
) {
    resultado->total_eventos  = cantidad;
    resultado->suma_valores   = 0;
    resultado->valor_maximo   = eventos[0].value;
    resultado->eventos_activos = 0;

    for (int32_t i = 0; i < cantidad; i++) {
        resultado->suma_valores += eventos[i].value;
        if (eventos[i].value > resultado->valor_maximo)
            resultado->valor_maximo = eventos[i].value;
        if (eventos[i].flag == 'A')
            resultado->eventos_activos++;
    }
}

/* ------------------------------------------------------------------ */
/*  Offsets reales: para mostrar en Python donde cae cada campo       */
/* ------------------------------------------------------------------ */
int32_t offset_flag_normal()       { return (int32_t)offsetof(EventoNormal, flag);  }
int32_t offset_value_normal()      { return (int32_t)offsetof(EventoNormal, value); }
int32_t offset_id_normal()         { return (int32_t)offsetof(EventoNormal, id);    }

int32_t offset_flag_packed()       { return (int32_t)offsetof(EventoEmpaquetado, flag);  }
int32_t offset_value_packed()      { return (int32_t)offsetof(EventoEmpaquetado, value); }
int32_t offset_id_packed()         { return (int32_t)offsetof(EventoEmpaquetado, id);    }

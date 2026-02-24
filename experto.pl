% ============================================================
%  SISTEMA EXPERTO DE DIAGNÓSTICO MÉDICO
%  Base de Conocimientos - experto.pl
% ============================================================

% ------------------------------------------------------------
%  HECHOS: síntomas por enfermedad
%  sintoma(Enfermedad, Sintoma).
% ------------------------------------------------------------

% Gripe
sintoma(gripe, fiebre).
sintoma(gripe, dolor_muscular).
sintoma(gripe, dolor_cabeza).
sintoma(gripe, congestion_nasal).
sintoma(gripe, tos).
sintoma(gripe, fatiga).
sintoma(gripe, escalofrios).

% Resfriado común
sintoma(resfriado, congestion_nasal).
sintoma(resfriado, estornudos).
sintoma(resfriado, dolor_garganta).
sintoma(resfriado, tos_leve).
sintoma(resfriado, ojos_llorosos).

% COVID-19
sintoma(covid19, fiebre).
sintoma(covid19, tos_seca).
sintoma(covid19, fatiga).
sintoma(covid19, perdida_olfato).
sintoma(covid19, perdida_gusto).
sintoma(covid19, dolor_cabeza).
sintoma(covid19, dificultad_respirar).
sintoma(covid19, dolor_muscular).

% Dengue
sintoma(dengue, fiebre_alta).
sintoma(dengue, dolor_cabeza_severo).
sintoma(dengue, dolor_detras_ojos).
sintoma(dengue, dolor_muscular).
sintoma(dengue, erupcion_cutanea).
sintoma(dengue, nauseas).
sintoma(dengue, vomitos).

% Gastritis
sintoma(gastritis, dolor_estomago).
sintoma(gastritis, nauseas).
sintoma(gastritis, ardor_estomago).
sintoma(gastritis, vomitos).
sintoma(gastritis, perdida_apetito).
sintoma(gastritis, sensacion_llenura).

% Hipertensión
sintoma(hipertension, dolor_cabeza).
sintoma(hipertension, mareos).
sintoma(hipertension, vision_borrosa).
sintoma(hipertension, zumbido_oidos).
sintoma(hipertension, fatiga).
sintoma(hipertension, palpitaciones).

% Alergia
sintoma(alergia, estornudos).
sintoma(alergia, congestion_nasal).
sintoma(alergia, picazon_ojos).
sintoma(alergia, ojos_llorosos).
sintoma(alergia, erupcion_cutanea).
sintoma(alergia, picazon_piel).

% Anemia
sintoma(anemia, fatiga).
sintoma(anemia, palidez).
sintoma(anemia, mareos).
sintoma(anemia, dificultad_respirar).
sintoma(anemia, palpitaciones).
sintoma(anemia, dolor_cabeza).

% ------------------------------------------------------------
%  HECHOS: tratamientos por enfermedad
%  tratamiento(Enfermedad, Descripcion).
% ------------------------------------------------------------

tratamiento(gripe,
    'Reposo absoluto, hidratación abundante, paracetamol o ibuprofeno para la fiebre y el dolor. Consultar médico si los síntomas persisten más de 7 días o se agravan.').

tratamiento(resfriado,
    'Reposo, líquidos calientes, descongestionantes nasales de venta libre. Los síntomas suelen desaparecer en 7 a 10 días sin tratamiento específico.').

tratamiento(covid19,
    'Aislamiento inmediato, reposo y buena hidratación. Tomar paracetamol para la fiebre. Consultar a un médico y realizarse una prueba diagnóstica. En caso de dificultad respiratoria, acudir a urgencias.').

tratamiento(dengue,
    'Reposo y abundante hidratación oral. Tomar paracetamol para la fiebre; NO tomar aspirina ni ibuprofeno. Monitorear signos de alarma como sangrado o dolor abdominal severo. Requiere atención médica urgente.').

tratamiento(gastritis,
    'Evitar alimentos irritantes, alcohol y tabaco. Tomar antiácidos o inhibidores de la bomba de protones según indicación médica. Comer en pequeñas porciones varias veces al día. Consultar médico para descartar infección por H. pylori.').

tratamiento(hipertension,
    'Reducir el consumo de sal y alimentos grasos. Hacer ejercicio moderado regularmente. Evitar el estrés. Es necesaria la evaluación médica para recibir tratamiento farmacológico si se requiere. No suspender medicamentos sin consultar al médico.').

tratamiento(alergia,
    'Identificar y evitar el alérgeno causante. Tomar antihistamínicos de venta libre para aliviar los síntomas. En casos severos, consultar a un alergólogo para tratamiento de inmunoterapia.').

tratamiento(anemia,
    'Consumir alimentos ricos en hierro como carnes rojas, legumbres y verduras de hoja verde. El médico puede indicar suplementos de hierro o vitamina B12. Es fundamental identificar la causa subyacente mediante análisis de sangre.').

% ------------------------------------------------------------
%  REGLAS DE DIAGNÓSTICO
% ------------------------------------------------------------

% Cuenta cuántos síntomas del paciente coinciden con los de una enfermedad
contar_coincidencias(Enfermedad, SintomasPaciente, Conteo) :-
    findall(S, (member(S, SintomasPaciente), sintoma(Enfermedad, S)), Coincidencias),
    length(Coincidencias, Conteo).

% Lista todas las enfermedades conocidas sin duplicados
enfermedades_conocidas(Enfermedades) :-
    findall(E, sintoma(E, _), Lista),
    list_to_set(Lista, Enfermedades).

% Diagnóstico: devuelve pares (Conteo, Enfermedad) con al menos 2 coincidencias
posibles_diagnosticos(SintomasPaciente, Diagnosticos) :-
    enfermedades_conocidas(Enfermedades),
    findall(
        Conteo-Enfermedad,
        (
            member(Enfermedad, Enfermedades),
            contar_coincidencias(Enfermedad, SintomasPaciente, Conteo),
            Conteo >= 2
        ),
        Lista
    ),
    msort(Lista, Ordenada),
    reverse(Ordenada, Diagnosticos).

% Diagnóstico principal (el de mayor coincidencia)
diagnostico_principal(SintomasPaciente, Enfermedad, Conteo) :-
    posibles_diagnosticos(SintomasPaciente, [Conteo-Enfermedad | _]).

% Obtener tratamiento de una enfermedad
obtener_tratamiento(Enfermedad, Tratamiento) :-
    tratamiento(Enfermedad, Tratamiento).

% Obtener todos los síntomas de una enfermedad (para reporte)
sintomas_de(Enfermedad, Sintomas) :-
    findall(S, sintoma(Enfermedad, S), Sintomas).

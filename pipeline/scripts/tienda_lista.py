"""La Nogalera · el surtido de la tienda interna (mini súper con servicio a domicilio y dos puertas: a la calle y al fraccionamiento).
No es un súper completo: son las referencias típicas y de mayor rotación, escogidas para que la despensa de la casa ayude a vivir más y mejor.
Cada renglón: producto | presentación | marcas.  Marcas: R = rotación alta (nunca debe faltar), L = suma a la longevidad (comida de verdad,
fibra, grasas buenas, poco azúcar), M = con medida (se tiene porque se pide, pero no se promueve). Lo usa sitio_tienda.py."""
SURTIDO = [
("Frutas", "Fresca, de temporada y de la región primero. Es lo que va en la entrada.", """
Plátano Tabasco | kg | RL
Manzana roja | kg | RL
Manzana verde | kg | L
Naranja para jugo | kg | RL
Limón sin semilla | kg | RL
Limón amarillo | pieza | L
Toronja | kg | L
Mandarina | kg | L
Papaya maradol | kg | RL
Piña miel | pieza | L
Melón chino | pieza | L
Sandía | kg | L
Uva sin semilla | 500 g | L
Fresa | 454 g | RL
Arándano azul | 170 g | L
Frambuesa | 170 g | L
Zarzamora | 170 g | L
Mango ataulfo | kg | L
Pera | kg | L
Durazno | kg | L
Ciruela | kg | L
Kiwi | pieza | L
Guayaba | kg | L
Granada | pieza | L
Higo | 250 g | L
Tuna | kg | L
Coco fresco | pieza | L
Aguacate hass | kg | RL
Jitomate saladet | kg | RL
Jitomate cherry | 250 g | L
Tomate verde | kg | L
Dátil medjool | 250 g | L
Fruta picada del día | vaso 400 g | RL
Coctel de fruta sin azúcar | 1 kg | L
"""),
("Verduras y hortalizas", "Lo que más pesa en una dieta larga: hojas verdes, crucíferas y colores.", """
Cebolla blanca | kg | RL
Cebolla morada | kg | L
Ajo | cabeza | RL
Papa blanca | kg | R
Camote | kg | L
Zanahoria | kg | RL
Calabacita | kg | RL
Chayote | kg | L
Pepino | kg | RL
Brócoli | pieza | RL
Coliflor | pieza | L
Col blanca | pieza | L
Col morada | pieza | L
Col rizada (kale) | manojo | L
Espinaca | 300 g | RL
Acelga | manojo | L
Lechuga romana | pieza | RL
Lechuga orejona | pieza | L
Mezcla de lechugas lavada | 300 g | L
Arúgula | 150 g | L
Apio | pieza | L
Pimiento morrón rojo | kg | L
Pimiento morrón verde | kg | L
Pimiento amarillo | kg | L
Champiñón | 400 g | RL
Portobello | 250 g | L
Setas | 250 g | L
Elote | pieza | L
Ejote | 500 g | L
Chícharo | 500 g | L
Betabel | kg | L
Rábano | manojo | L
Nopal limpio | 500 g | RL
Berenjena | kg | L
Espárrago | manojo | L
Calabaza de castilla | kg | L
Jícama | kg | L
Germinado de alfalfa | 100 g | L
Germinado de soya | 250 g | L
Cebollita cambray | manojo | L
Poro | pieza | L
Verdura picada para caldo | 500 g | RL
Ensalada lista del día | 300 g | RL
Jengibre fresco | 100 g | L
Cúrcuma fresca | 100 g | L
"""),
("Hierbas frescas y chiles", "Sabor sin sal ni azúcar.", """
Cilantro | manojo | RL
Perejil | manojo | L
Hierbabuena | manojo | L
Albahaca | manojo | L
Epazote | manojo | L
Romero | manojo | L
Tomillo | manojo | L
Menta | manojo | L
Cebollín | manojo | L
Chile serrano | 250 g | RL
Chile jalapeño | 250 g | RL
Chile habanero | 100 g | L
Chile poblano | kg | L
Chile güero | 250 g | L
Chile guajillo seco | 100 g | L
Chile ancho seco | 100 g | L
Chile pasilla seco | 100 g | L
Chile de árbol seco | 50 g | L
Chile chipotle seco | 100 g | L
Hoja de laurel fresca | manojo | L
"""),
("Frutos secos, semillas y fruta deshidratada", "La nuez es de casa: la de los nogales del fraccionamiento va primero.", """
Nuez pecana de La Nogalera en mitades | 250 g | RL
Nuez pecana de La Nogalera con cáscara | 1 kg | L
Almendra natural | 250 g | RL
Nuez de Castilla | 200 g | L
Pistache natural sin sal | 200 g | L
Nuez de la India natural | 200 g | L
Cacahuate natural sin sal | 250 g | L
Avellana | 200 g | L
Piñón | 100 g | L
Mezcla de nueces sin sal | 300 g | RL
Semilla de girasol sin sal | 200 g | L
Pepita de calabaza | 200 g | L
Ajonjolí | 200 g | L
Chía | 250 g | RL
Linaza molida | 250 g | L
Semilla de cáñamo | 200 g | L
Amaranto natural | 200 g | L
Pasa sin azúcar añadida | 250 g | L
Arándano deshidratado sin azúcar | 200 g | L
Ciruela pasa | 250 g | L
Chabacano deshidratado | 200 g | L
Coco rallado sin azúcar | 200 g | L
Higo seco | 200 g | L
Mango deshidratado sin azúcar | 150 g | L
Barra de nuez y semillas sin azúcar añadida | 40 g | L
"""),
("Leguminosas", "El alimento más repetido en las zonas del mundo donde la gente vive más.", """
Frijol pinto | 1 kg | RL
Frijol negro | 1 kg | RL
Frijol bayo | 1 kg | L
Frijol peruano | 1 kg | L
Lenteja | 500 g | RL
Lenteja roja | 500 g | L
Garbanzo | 500 g | RL
Haba seca | 500 g | L
Alubia blanca | 500 g | L
Chícharo seco partido | 500 g | L
Soya texturizada | 300 g | L
Frijoles de la olla listos (sin manteca) | 500 g | RL
Frijoles refritos bajos en grasa | 430 g | R
Frijoles negros enteros en lata | 560 g | L
Garbanzo cocido en lata | 400 g | L
Lentejas cocidas en lata | 400 g | L
Hummus natural | 250 g | RL
Edamame congelado | 400 g | L
Tofu firme | 400 g | L
Tempeh | 250 g | L
"""),
("Arroz, pastas y granos enteros", "Integral como opción por defecto; el blanco se tiene porque se pide.", """
Arroz blanco | 1 kg | R
Arroz integral | 1 kg | RL
Arroz basmati | 1 kg | L
Arroz salvaje (mezcla) | 500 g | L
Quinoa | 500 g | L
Avena en hojuela entera | 1 kg | RL
Avena cortada (steel cut) | 800 g | L
Cebada perla | 500 g | L
Trigo sarraceno | 500 g | L
Cuscús integral | 500 g | L
Bulgur | 500 g | L
Maíz pozolero precocido | 1 kg | L
Maíz palomero natural | 500 g | L
Espagueti | 500 g | R
Espagueti integral | 500 g | L
Pasta corta (codo, pluma, fusilli) | 500 g | R
Pasta corta integral | 500 g | L
Pasta de lenteja o garbanzo | 250 g | L
Fideo | 200 g | R
Lasaña | 500 g |
Tallarín de arroz | 400 g |
Sopa de pasta para niños (letras, estrellas) | 200 g | R
"""),
("Pan y tortillas", "Pan del día por la mañana; tortilla caliente a mediodía.", """
Tortilla de maíz nixtamalizado | 1 kg | RL
Tortilla de maíz azul | 500 g | L
Tortilla de harina | 10 pzas | R
Tortilla de harina integral | 10 pzas | L
Tortilla de nopal | 500 g | L
Tostada horneada | 200 g | L
Totopo horneado | 250 g |
Pan de caja integral 100 % | 680 g | RL
Pan de caja blanco | 680 g | R
Pan de masa madre | pieza | L
Pan de granos y semillas | pieza | L
Bolillo | pieza | R
Telera | pieza | R
Pan pita integral | 6 pzas | L
Pan para hamburguesa | 8 pzas |
Pan para hot dog | 8 pzas |
Bagel integral | 4 pzas | L
Pan tostado integral | 210 g | L
Pan molido | 210 g |
Pan dulce del día (concha, cuerno) | pieza | M
Galleta salada integral | 400 g | L
Galleta de arroz inflado | 130 g | L
"""),
("Huevo y lácteos", "", """
Huevo blanco | 18 pzas | RL
Huevo blanco | 30 pzas | RL
Huevo de gallina libre | 12 pzas | L
Claras de huevo | 500 ml | L
Leche entera | 1 L | R
Leche semidescremada | 1 L | R
Leche deslactosada | 1 L | R
Leche deslactosada light | 1 L | R
Leche orgánica | 1 L | L
Leche en polvo | 500 g |
Leche evaporada | 360 g |
Leche condensada | 387 g | M
Media crema | 225 g |
Crema ácida | 450 ml | R
Crema ácida reducida en grasa | 450 ml |
Mantequilla sin sal | 225 g | R
Mantequilla con sal | 225 g |
Ghee (mantequilla clarificada) | 250 g | L
Yogur natural sin azúcar | 1 kg | RL
Yogur griego natural sin azúcar | 1 kg | RL
Yogur griego individual | 150 g | L
Yogur bebible sin azúcar añadida | 1 L | L
Yogur para niños sin azúcar añadida | 4 pzas | L
Kéfir natural | 1 L | L
Jocoque | 450 g | L
Requesón | 400 g | L
Queso cottage | 400 g | L
Gelatina sin azúcar lista | 4 pzas |
Flan | 4 pzas | M
"""),
("Quesos", "", """
Queso panela | 400 g | RL
Queso fresco | 400 g | RL
Queso Oaxaca | 400 g | R
Queso Chihuahua (menonita) | 400 g | R
Queso manchego | 400 g | R
Queso asadero | 400 g |
Queso cotija | 250 g |
Queso crema | 190 g | R
Queso de cabra | 150 g | L
Queso feta | 200 g | L
Queso parmesano rallado | 85 g |
Queso mozzarella fresco | 200 g |
Queso gouda | 200 g |
Queso amarillo en rebanadas | 144 g | M
Queso rallado para gratinar | 250 g |
Queso de cuerda | 6 pzas |
"""),
("Carnes y aves", "Cortes magros y porciones chicas; la carne roja, pocas veces por semana.", """
Pechuga de pollo sin piel | kg | RL
Pechuga de pollo fileteada | 600 g | RL
Muslo y pierna de pollo | kg | R
Pollo entero | kg |
Pollo rostizado del día | pieza | R
Molida de pollo o pavo | 500 g | L
Pechuga de pavo natural | 500 g | L
Molida de res 90/10 | 500 g | R
Bistec de res | 500 g | R
Arrachera natural | 600 g |
Rib eye | 400 g | M
Sirloin | 400 g |
Diezmillo para asar | kg |
Carne para deshebrar (falda) | kg |
Chambarete y hueso para caldo | kg | L
Milanesa de res | 500 g |
Lomo de cerdo | kg |
Chuleta de cerdo | 500 g |
Costilla de cerdo | kg | M
Carne seca (machaca) | 100 g |
Chorizo | 250 g | M
Hígado de res | 500 g | L
Caldo de huesos listo | 1 L | L
"""),
("Pescados y mariscos", "Dos veces por semana: los azules (salmón, sardina, atún) son los que más aportan.", """
Filete de salmón | 400 g | RL
Filete de tilapia | 500 g | R
Filete de robalo | 400 g | L
Filete de huachinango | 400 g | L
Atún fresco en medallón | 300 g | L
Trucha | pieza | L
Camarón mediano crudo | 500 g | R
Camarón cocido pelado | 400 g |
Pulpo cocido | 400 g | L
Surimi | 250 g |
Salmón ahumado | 100 g | L
Ceviche del día | 300 g | L
Filete de pescado empanizado horneado | 400 g |
Atún en agua | lata 140 g | RL
Atún en aceite de oliva | lata 140 g | L
Sardina en aceite de oliva | lata 125 g | RL
Sardina en tomate | lata 425 g | L
Salmón en lata | 150 g | L
Anchoas | 50 g | L
Mejillones en escabeche | lata 110 g | L
"""),
("Salchichonería", "Se tiene porque se pide. Las versiones naturales, sin nitritos, van al frente.", """
Jamón de pavo natural bajo en sodio | 250 g | R
Pechuga de pavo en rebanadas sin nitritos | 250 g | L
Jamón de pierna | 250 g | M
Jamón serrano | 100 g | M
Salchicha de pavo | 500 g | M
Tocino | 250 g | M
Tocino de pavo | 250 g | M
Salami | 100 g | M
Pepperoni | 100 g | M
Chorizo español | 200 g | M
Paté | 100 g | M
"""),
("Congelados", "Verdura y fruta congelada: igual de buena que la fresca y no se echa a perder.", """
Mezcla de verduras congeladas | 500 g | RL
Brócoli congelado | 500 g | L
Espinaca congelada | 500 g | L
Chícharo congelado | 500 g | L
Elote desgranado congelado | 500 g | L
Mezcla para salteado (wok) | 500 g | L
Mezcla de frutos rojos congelados | 500 g | RL
Mango congelado en cubos | 500 g | L
Fresa congelada | 500 g | L
Plátano congelado para licuado | 500 g | L
Pulpa de açaí sin azúcar | 400 g | L
Hamburguesa de res | 4 pzas |
Hamburguesa de lenteja o garbanzo | 4 pzas | L
Nuggets de pollo horneados | 500 g | M
Papa a la francesa para horno | 1 kg | M
Pizza congelada | pieza | M
Pizza de masa de coliflor | pieza |
Tamales | 6 pzas |
Hielo en cubo | 5 kg | R
Hielo en cubo | 2 kg | R
Helado de vainilla | 1 L | M
Helado de fruta sin azúcar añadida | 500 ml |
Paletas de fruta natural | 6 pzas | L
"""),
("Enlatados y conservas", "", """
Puré de tomate | 210 g | R
Puré de tomate | 1 kg | R
Tomate triturado sin sal añadida | 400 g | L
Pasta de tomate | 170 g |
Salsa para pasta de tomate natural | 680 g |
Elote en grano | lata 220 g | R
Chícharo y zanahoria | lata 220 g |
Champiñón rebanado | lata 186 g |
Chile jalapeño en rajas | lata 220 g | R
Chile chipotle adobado | lata 215 g | R
Chile en vinagre | lata 380 g |
Aceituna verde | 240 g | L
Aceituna negra | 240 g | L
Alcaparras | 100 g | L
Pepinillos | 473 g |
Palmito | lata 400 g | L
Corazones de alcachofa | 390 g | L
Pimiento morrón asado | 215 g | L
Chucrut (col fermentada) | 500 g | L
Kimchi | 400 g | L
Duraznos en almíbar ligero | 820 g | M
Piña en su jugo | lata 560 g |
Coctel de frutas en su jugo | lata 850 g |
Leche de coco | lata 400 ml | L
Caldo de pollo líquido bajo en sodio | 1 L | R
Caldo de verduras líquido | 1 L | L
Sopa de lentejas lista | 400 g | L
Crema de verduras lista | 500 ml | L
"""),
("Aceites, vinagres y grasas", "Aceite de oliva extra virgen como el aceite de la casa.", """
Aceite de oliva extra virgen | 500 ml | RL
Aceite de oliva extra virgen | 1 L | RL
Aceite de oliva extra virgen | 3 L | L
Aceite de aguacate | 500 ml | RL
Aceite de coco virgen | 420 ml |
Aceite de ajonjolí | 250 ml | L
Aceite de canola | 900 ml | R
Aceite en aerosol de oliva | 141 g | L
Vinagre de manzana con madre | 473 ml | L
Vinagre blanco | 1 L | R
Vinagre balsámico | 250 ml | L
Vinagre de arroz | 300 ml |
Vinagre de vino tinto | 500 ml | L
Manteca de cerdo | 500 g | M
"""),
("Salsas, aderezos y condimentos", "La cátsup y la mayonesa van en dos versiones: la de siempre y la que no tiene azúcar añadida o está hecha con aceite de aguacate.", """
Cátsup (ketchup) | 397 g | R
Cátsup sin azúcar añadida | 370 g | L
Mostaza amarilla | 226 g | R
Mostaza Dijon | 215 g | L
Mostaza antigua (en grano) | 210 g | L
Mayonesa | 390 g | R
Mayonesa de aceite de aguacate | 350 g | L
Mayonesa con limón | 390 g |
Salsa de soya baja en sodio | 290 ml | R
Salsa inglesa | 290 ml | R
Jugo sazonador | 100 ml |
Salsa picante de botella (tipo Valentina) | 370 ml | R
Salsa tipo Tabasco | 60 ml |
Salsa habanera | 150 ml |
Salsa macha | 240 g | L
Salsa verde lista | 450 g | R
Salsa roja lista | 450 g | R
Salsa casera martajada del día | 250 g | RL
Pico de gallo del día | 250 g | L
Guacamole del día | 250 g | L
Salsa BBQ | 510 g | M
Salsa BBQ sin azúcar añadida | 400 g |
Salsa teriyaki | 300 ml | M
Salsa para pizza | 400 g |
Pesto | 190 g | L
Tahini | 300 g | L
Aderezo ranch | 473 ml | M
Aderezo César | 473 ml | M
Vinagreta de aceite de oliva | 250 ml | L
Mole en pasta | 235 g |
Pipián en pasta | 235 g |
Adobo en pasta | 235 g |
Achiote | 110 g |
Chamoy | 500 ml | M
Chile en polvo con limón (tipo Tajín) | 142 g | R
Chile en polvo bajo en sodio | 142 g |
Miso | 300 g | L
"""),
("Especias y sazonadores", "", """
Sal de mar | 1 kg | R
Sal de mesa yodada | 1 kg | R
Sal rosa del Himalaya | 400 g |
Sal baja en sodio | 300 g | L
Pimienta negra molida | 60 g | R
Pimienta negra entera con molino | 50 g | L
Ajo en polvo | 80 g | R
Cebolla en polvo | 80 g |
Comino molido | 50 g | R
Orégano seco | 30 g | RL
Canela en raja | 50 g | RL
Canela molida | 60 g | L
Cúrcuma molida | 60 g | L
Jengibre molido | 50 g | L
Paprika | 60 g | L
Pimentón ahumado | 60 g | L
Curry en polvo | 60 g | L
Clavo | 30 g |
Pimienta gorda | 30 g |
Nuez moscada | 40 g |
Laurel seco | 15 g | L
Tomillo seco | 20 g | L
Romero seco | 20 g | L
Hierbas finas | 30 g | L
Chile quebrado | 50 g |
Chile piquín | 50 g |
Sazonador para carne | 150 g |
Sazonador para pollo bajo en sodio | 150 g |
Caldo de pollo en polvo | 450 g | R
Consomé de tomate | 450 g |
Vainilla natural | 120 ml | L
Bicarbonato de sodio | 220 g | R
"""),
("Azúcar, endulzantes, harinas y repostería", "", """
Azúcar estándar | 1 kg | RM
Azúcar mascabado | 1 kg | M
Azúcar glass | 500 g | M
Piloncillo | 250 g | M
Miel de abeja pura | 500 g | R
Miel de agave | 330 g |
Jarabe de maple puro | 250 ml |
Stevia en sobres | 100 pzas | R
Fruta del monje (monk fruit) | 200 g | L
Eritritol | 400 g |
Harina de trigo | 1 kg | R
Harina de trigo integral | 1 kg | L
Harina de maíz nixtamalizado | 1 kg | RL
Harina de avena | 500 g | L
Harina de almendra | 400 g | L
Harina para hot cakes | 800 g | R
Harina para hot cakes integral con avena | 800 g | L
Fécula de maíz | 425 g |
Polvo para hornear | 100 g |
Levadura seca | 3 sobres |
Cocoa natural sin azúcar | 200 g | L
Chocolate de mesa | 540 g | M
Chispas de chocolate amargo | 250 g |
Grenetina | 4 sobres |
Gelatina en polvo | 140 g | M
Gelatina en polvo sin azúcar | 20 g |
"""),
("Desayuno", "", """
Granola sin azúcar añadida | 500 g | RL
Muesli | 500 g | L
Cereal de fibra de trigo | 400 g | L
Cereal de hojuela de maíz | 500 g | R
Cereal infantil | 500 g | M
Cereal infantil bajo en azúcar | 400 g |
Avena instantánea natural | 400 g | L
Crema de cacahuate natural (solo cacahuate) | 340 g | RL
Crema de almendra | 250 g | L
Crema de avellana con cacao | 350 g | M
Mermelada de fresa | 270 g | M
Mermelada sin azúcar añadida | 270 g |
Cajeta | 310 g | M
Miel de maple para hot cakes | 500 ml | M
Barra de avena | 6 pzas | M
Barra de proteína | 60 g |
Proteína en polvo de suero | 900 g |
Proteína vegetal en polvo | 900 g | L
Colágeno hidrolizado | 300 g |
"""),
("Café, té e infusiones", "", """
Café de grano tostado de altura | 500 g | RL
Café molido | 400 g | RL
Café soluble | 200 g | R
Café descafeinado | 250 g |
Café en cápsulas | 10 pzas | R
Café frío listo sin azúcar | 300 ml |
Filtros para cafetera | 100 pzas | R
Té verde | 25 sobres | RL
Té negro | 25 sobres | L
Té matcha | 50 g | L
Té de manzanilla | 25 sobres | RL
Té de hierbabuena | 25 sobres | L
Té de jengibre y limón | 25 sobres | L
Té de tila y pasiflora | 25 sobres | L
Té de jamaica | 25 sobres | L
Flor de jamaica | 250 g | RL
Té chai | 20 sobres |
Té rooibos | 20 sobres | L
Chocolate en polvo | 400 g | M
Sustituto de crema para café | 400 g | M
"""),
("Agua y bebidas", "El agua va primero y al precio más bajo de la tienda.", """
Agua purificada en garrafón | 20 L | RL
Agua purificada | 10 L | RL
Agua purificada | 1.5 L | RL
Agua purificada | 600 ml | RL
Agua purificada | paquete 24 × 500 ml | RL
Agua mineral | 2 L | RL
Agua mineral | 355 ml lata | RL
Agua mineral de manantial (tipo Topo Chico) | 600 ml | RL
Agua mineral con sabor sin azúcar | 355 ml | L
Agua alcalina | 1 L |
Agua de coco natural | 1 L | L
Suero oral | 625 ml | R
Bebida con electrolitos sin azúcar | 600 ml | L
Bebida deportiva | 600 ml | M
Jugo de naranja recién exprimido | 1 L | R
Jugo verde del día | 500 ml | L
Jugo de tomate | 1 L | L
Jugo de manzana sin azúcar añadida | 1 L |
Néctar de fruta | 1 L | M
Agua fresca del día sin azúcar (jamaica, pepino, limón) | 1 L | RL
Kombucha | 473 ml | L
Refresco de cola | 600 ml | RM
Refresco de cola | 2.5 L | RM
Refresco de cola sin azúcar | 600 ml | R
Refresco de sabor | 2 L | M
Bebida energética | 250 ml | M
Bebida energética sin azúcar | 250 ml | M
Té helado sin azúcar | 500 ml |
Concentrado de horchata | 700 ml | M
"""),
("Bebidas vegetales", "", """
Bebida de almendra sin azúcar | 946 ml | RL
Bebida de avena sin azúcar | 946 ml | L
Bebida de coco sin azúcar | 946 ml | L
Bebida de soya sin azúcar | 946 ml | L
Bebida de arroz | 946 ml |
Bebida de almendra con vainilla | 946 ml |
Yogur de coco natural | 150 g | L
Crema vegetal para cocinar | 200 ml |
"""),
("Vinos, cervezas y licores", "Con medida. Se vende a mayores de edad, con horario.", """
Vino tinto de Parras | 750 ml | M
Vino tinto del Valle de Guadalupe | 750 ml | M
Vino tinto de mesa | 750 ml | M
Vino blanco | 750 ml | M
Vino rosado | 750 ml | M
Vino espumoso | 750 ml | M
Cerveza clara | 6 × 355 ml | RM
Cerveza clara | 12 × 355 ml | RM
Cerveza oscura | 6 × 355 ml | M
Cerveza ligera | 6 × 355 ml | M
Cerveza artesanal de la región | 355 ml | M
Cerveza sin alcohol | 6 × 355 ml |
Tequila blanco | 750 ml | M
Tequila reposado | 750 ml | M
Mezcal | 750 ml | M
Whisky | 750 ml | M
Ron | 750 ml | M
Vodka | 750 ml | M
Ginebra | 750 ml | M
Brandy | 700 ml | M
Sotol de Coahuila | 750 ml | M
Agua quina | 355 ml | M
Clamato | 946 ml | M
Sangrita | 946 ml | M
"""),
("Botanas y antojos", "Las horneadas y las de nuez al frente; las fritas, atrás.", """
Palomitas naturales para microondas | 3 pzas | L
Palomitas con mantequilla | 3 pzas | M
Papas fritas | 170 g | RM
Papas horneadas | 150 g |
Totopos de maíz horneados con sal | 200 g |
Frituras de maíz | 170 g | M
Chicharrón de cerdo | 100 g | M
Chips de vegetales horneados | 100 g |
Chips de plátano | 150 g |
Chips de kale | 60 g | L
Cacahuate japonés | 200 g | M
Cacahuate enchilado | 200 g | M
Garbanzo tostado enchilado | 150 g | L
Habas enchiladas | 150 g | L
Galletas saladas | 500 g | R
Galletas María | 170 g | R
Galletas de avena | 300 g | M
Galletas de chocolate | 300 g | M
Galletas integrales con fibra | 250 g |
Obleas de amaranto | 100 g | L
Alegría de amaranto | 4 pzas | L
"""),
("Chocolates y dulces", "", """
Chocolate amargo 70 % cacao | 100 g | RL
Chocolate amargo 85 % cacao | 100 g | L
Chocolate con leche | 100 g | M
Chocolate con almendra | 100 g | M
Chocolates surtidos de regalo | 200 g | M
Chicle sin azúcar | 14 pzas | R
Pastillas de menta sin azúcar | 20 g | R
Gomitas | 150 g | M
Paleta de caramelo | 10 pzas | M
Dulce de tamarindo | 10 pzas | M
Malvaviscos | 255 g | M
Ate con queso | 250 g | M
"""),
("Comida lista y para llevar", "Hecha en la cocina de la tienda, con receta corta y etiqueta de lo que lleva.", """
Guisado del día con arroz integral y verdura | 450 g | RL
Caldo de pollo con verduras | 1 L | RL
Sopa de lentejas | 500 ml | L
Crema de calabaza | 500 ml | L
Ensalada con pollo a la plancha | 350 g | RL
Ensalada mediterránea de garbanzo | 300 g | L
Bowl de salmón con quinoa | 400 g | L
Sándwich de pavo en pan integral | pieza | R
Wrap de pollo y verduras | pieza | L
Burrito de frijol y queso | pieza | R
Chilaquiles horneados | 400 g |
Tacos de guisado (orden de 3) | orden | R
Arroz integral cocido | 400 g | L
Pollo deshebrado | 400 g | RL
Verduras al vapor | 400 g | L
Fruta con yogur y granola | 350 g | RL
Avena trasnochada con chía | 300 g | L
Licuado de proteína | 500 ml | L
Lonchera escolar del día | pieza | RL
Charola de botana (verdura, hummus y nuez) | 600 g | L
Charola de quesos y carnes frías | 600 g | M
Pastel del día | rebanada | M
"""),
("Bebés y niños", "", """
Pañal etapa recién nacido | 40 pzas | R
Pañal etapa 1 | 40 pzas | R
Pañal etapa 2 | 40 pzas | R
Pañal etapa 3 | 40 pzas | R
Pañal etapa 4 | 40 pzas | R
Pañal etapa 5 | 40 pzas | R
Pañal etapa 6 | 36 pzas | R
Calzón entrenador | 22 pzas |
Pañal para alberca | 12 pzas |
Toallitas húmedas para bebé | 80 pzas | R
Fórmula infantil etapa 1 | 800 g | R
Fórmula infantil etapa 2 | 800 g | R
Fórmula infantil etapa 3 | 800 g | R
Fórmula sin lactosa | 400 g |
Cereal para bebé de avena | 270 g |
Papilla de fruta sin azúcar añadida | 113 g | R
Papilla de verdura | 113 g |
Puré de fruta en bolsita | 90 g | R
Galletas para bebé | 150 g |
Agua para bebé | 1 L |
Crema para rozaduras | 110 g | R
Champú para bebé | 400 ml |
Jabón líquido para bebé | 400 ml |
Aceite para bebé | 200 ml |
Biberón | pieza |
Chupón | 2 pzas |
Protector solar infantil FPS 50 | 120 ml | L
Repelente de insectos infantil | 120 ml |
Suero oral pediátrico | 500 ml | R
Jugo infantil sin azúcar añadida | 6 × 125 ml |
"""),
("Vitaminas y suplementos", "Lo que más evidencia tiene, sin promesas. Junto al mostrador de la farmacia, para que se pregunte antes de comprar.", """
Multivitamínico para adulto | 60 tabletas | R
Multivitamínico para mayores de 50 | 60 tabletas | L
Multivitamínico infantil | 60 gomitas |
Vitamina D3 | 60 cápsulas | RL
Vitamina D3 con K2 | 60 cápsulas | L
Vitamina C | 100 tabletas | R
Vitamina C efervescente | 20 tabletas | R
Complejo B | 60 tabletas | R
Vitamina B12 | 60 tabletas | L
Ácido fólico | 90 tabletas |
Omega 3 (aceite de pescado) | 120 cápsulas | RL
Omega 3 vegetal (alga) | 60 cápsulas | L
Magnesio (glicinato o citrato) | 90 cápsulas | RL
Calcio con vitamina D | 60 tabletas |
Zinc | 60 tabletas |
Hierro | 30 tabletas |
Potasio | 60 tabletas |
Probióticos | 30 cápsulas | L
Fibra de psyllium | 400 g | L
Creatina monohidratada | 300 g | L
Colágeno con vitamina C | 300 g |
Coenzima Q10 | 30 cápsulas |
Melatonina | 60 tabletas |
Glucosamina con condroitina | 60 tabletas |
Cúrcuma con pimienta negra | 60 cápsulas |
Vitaminas prenatales | 30 tabletas |
Electrolitos en polvo sin azúcar | 20 sobres | L
Levadura nutricional | 150 g | L
Espirulina | 100 tabletas |
Biotina | 60 tabletas |
"""),
("Botiquín y farmacia sin receta", "Lo de todos los días y lo de una urgencia chica a las once de la noche.", """
Paracetamol 500 mg | 20 tabletas | R
Paracetamol infantil | 120 ml | R
Ibuprofeno 400 mg | 20 tabletas | R
Ibuprofeno infantil | 120 ml |
Ácido acetilsalicílico | 40 tabletas |
Naproxeno | 20 tabletas |
Antigripal | 12 tabletas | R
Antigripal infantil | 120 ml |
Jarabe para la tos | 120 ml | R
Pastillas para la garganta | 16 pzas | R
Descongestionante nasal | 20 ml |
Solución salina nasal | 100 ml | L
Antihistamínico (loratadina) | 10 tabletas | R
Antiácido masticable | 50 tabletas | R
Omeprazol | 14 cápsulas |
Sal de uvas | 12 sobres | R
Antidiarreico | 12 tabletas |
Laxante suave | 20 tabletas |
Antiespasmódico | 20 tabletas |
Pastillas para el mareo | 10 tabletas |
Gotas para los ojos | 15 ml |
Pomada para golpes | 60 g |
Crema antibiótica | 15 g |
Crema con hidrocortisona | 15 g |
Gel de árnica | 100 g |
Alcohol etílico 70 % | 500 ml | R
Agua oxigenada | 480 ml |
Antiséptico en aerosol | 120 ml |
Curitas surtidas | 40 pzas | R
Gasas estériles | 10 pzas |
Venda elástica | pieza |
Cinta micropore | pieza |
Algodón | 100 g |
Termómetro digital | pieza | L
Oxímetro de pulso | pieza | L
Baumanómetro digital | pieza | L
Glucómetro y tiras | juego | L
Cubrebocas | 10 pzas |
Gel antibacterial | 500 ml | R
Prueba de embarazo | pieza |
Preservativos | 3 pzas | R
Bolsa de agua caliente | pieza |
Compresa fría y caliente | pieza |
"""),
("Higiene personal", "", """
Jabón de tocador en barra | 4 pzas | R
Jabón neutro en barra | 3 pzas | L
Jabón líquido para manos | 500 ml | R
Jabón líquido corporal | 750 ml | R
Champú | 750 ml | R
Champú anticaspa | 400 ml |
Acondicionador | 750 ml | R
Crema para peinar | 300 ml |
Gel para cabello | 250 g |
Desodorante en barra para hombre | pieza | R
Desodorante en barra para mujer | pieza | R
Desodorante en aerosol | pieza | R
Desodorante sin aluminio | pieza |
Rastrillos desechables | 5 pzas | R
Repuestos para rastrillo | 4 pzas |
Espuma para afeitar | 200 ml |
Loción para después de afeitar | 100 ml |
Crema corporal | 400 ml | R
Crema corporal sin fragancia | 400 ml | L
Crema para manos | 75 ml |
Talco | 200 g |
Hisopos de algodón | 150 pzas | R
Cortaúñas | pieza |
Peine y cepillo | pieza |
Ligas y pasadores para cabello | paquete |
Esponja de baño | pieza |
Tinte para cabello | caja |
Aerosol fijador | 300 ml |
Perfume de bolsillo | 30 ml |
Pañuelos desechables | 90 pzas | R
Pañuelos de bolsillo | 6 pzas | R
"""),
("Cuidado bucal", "", """
Pasta de dientes con flúor | 150 ml | RL
Pasta de dientes para niños | 75 ml | R
Pasta para dientes sensibles | 100 ml |
Cepillo de dientes suave | 2 pzas | RL
Cepillo de dientes infantil | pieza | R
Cabezales para cepillo eléctrico | 2 pzas |
Hilo dental | 50 m | RL
Enjuague bucal sin alcohol | 500 ml | R
Cepillos interdentales | 6 pzas | L
Limpiador de lengua | pieza | L
"""),
("Piel y sol", "En Torreón, el protector solar es de diario.", """
Protector solar facial FPS 50 | 50 ml | RL
Protector solar corporal FPS 50 | 200 ml | RL
Protector solar en barra | pieza | L
Protector solar deportivo en aerosol | 170 g | L
Gel de sábila para después del sol | 250 ml |
Bálsamo labial con FPS | pieza | R
Crema facial hidratante | 50 ml |
Limpiador facial suave | 200 ml |
Agua micelar | 400 ml |
Toallitas desmaquillantes | 25 pzas |
Repelente de insectos | 200 ml | R
Crema para picaduras | 30 g |
"""),
("Cuidado femenino", "", """
Toallas femeninas regulares | 14 pzas | R
Toallas femeninas nocturnas | 10 pzas | R
Pantiprotectores | 40 pzas | R
Tampones | 16 pzas | R
Copa menstrual | pieza |
Toallitas íntimas | 20 pzas |
Jabón íntimo | 200 ml |
Analgésico para cólicos | 10 tabletas | R
"""),
("Papel y desechables", "Lo que no puede faltar nunca: se mide todos los días.", """
Papel de baño | 4 rollos | R
Papel de baño | 12 rollos | R
Papel de baño | 32 rollos | R
Papel de baño húmedo | 48 pzas |
Toallas de papel para cocina | 2 rollos | R
Toallas de papel para cocina | 6 rollos | R
Servilletas | 500 pzas | R
Servilletas de coctel | 100 pzas |
Platos desechables biodegradables | 20 pzas | R
Vasos desechables biodegradables | 25 pzas | R
Cubiertos desechables compostables | 24 pzas |
Vasos rojos para fiesta | 25 pzas |
Popotes de papel | 50 pzas |
Charolas de aluminio desechables | 3 pzas |
Manteles desechables | pieza |
Velas de cumpleaños | paquete | R
Globos | 12 pzas |
Bolsas de regalo y moño | pieza |
"""),
("Limpieza del hogar", "", """
Cloro | 1 L | R
Cloro | 3.75 L | R
Limpiador multiusos | 1 L | R
Limpiador multiusos biodegradable | 1 L | L
Limpiador de pisos con aroma | 1 L | R
Limpiador para pisos de madera | 1 L |
Limpiador de vidrios | 650 ml | R
Limpiador para baño | 650 ml | R
Desinfectante en aerosol | 400 g | R
Toallitas desinfectantes | 35 pzas | R
Quitasarro | 500 ml |
Destapacaños | 1 L |
Desengrasante para cocina | 650 ml | R
Limpiador para horno y parrilla | 400 g |
Limpiador para acero inoxidable | 400 ml |
Pastillas para el sanitario | 2 pzas |
Aromatizante en aerosol | 400 ml | R
Aromatizante eléctrico y repuesto | pieza |
Velas aromáticas | pieza |
Insecticida en aerosol | 400 ml | R
Insecticida para cucarachas (gel) | pieza |
Trampa para moscas | pieza |
Lavatrastes líquido | 750 ml | R
Lavatrastes líquido biodegradable | 750 ml | L
Detergente para lavavajillas en pastillas | 30 pzas | R
Abrillantador para lavavajillas | 250 ml |
Sal para lavavajillas | 1 kg |
Esponja con fibra | 3 pzas | R
Fibra metálica | 2 pzas |
Fibra para teflón | 2 pzas |
Trapo de microfibra | 3 pzas | R
Jerga | pieza | R
Franela | pieza |
Guantes de látex para limpieza | par | R
Escoba | pieza |
Recogedor | pieza |
Trapeador | pieza |
Repuesto de trapeador | pieza |
Cubeta | pieza |
Cepillo para sanitario | pieza |
Plumero | pieza |
"""),
("Lavandería", "", """
Detergente líquido para ropa | 3 L | R
Detergente líquido para ropa | 5 L | R
Detergente en polvo | 3 kg | R
Detergente para ropa de bebé | 1.5 L |
Detergente hipoalergénico sin fragancia | 3 L | L
Detergente para ropa oscura | 1.5 L |
Suavizante de telas | 2.8 L | R
Suavizante para ropa de bebé | 1.5 L |
Quitamanchas | 650 ml | R
Blanqueador sin cloro | 1 L |
Jabón de barra para ropa | 400 g | R
Almidón en aerosol | 500 ml |
Pinzas para ropa | 24 pzas |
Bolsa para ropa delicada | pieza |
Toallitas para secadora | 40 pzas |
"""),
("Cocina: bolsas, envolturas y utensilios", "", """
Bolsas para basura grandes | 30 pzas | R
Bolsas para basura medianas | 30 pzas | R
Bolsas para basura chicas | 30 pzas | R
Bolsas compostables para orgánicos | 20 pzas | L
Bolsas resellables grandes | 20 pzas | R
Bolsas resellables medianas | 25 pzas | R
Bolsas para sándwich | 50 pzas | R
Papel aluminio | 15 m | R
Plástico adherente | 30 m | R
Papel encerado | 20 m |
Papel para hornear | 10 m |
Contenedores de vidrio con tapa | 3 pzas | L
Contenedores de plástico con tapa | 5 pzas |
Termo de acero inoxidable | pieza | L
Botella de agua reutilizable | pieza | L
Lonchera térmica | pieza |
Encendedor de cocina | pieza | R
Cerillos | 10 cajas | R
Palillos de dientes | 250 pzas |
Brochetas de madera | 100 pzas |
Moldes para panqué de papel | 50 pzas |
Filtro de agua de jarra (repuesto) | pieza | L
"""),
("Mascotas", "", """
Croquetas para perro adulto | 4 kg | R
Croquetas para perro adulto | 15 kg | R
Croquetas para cachorro | 4 kg | R
Croquetas para perro de raza pequeña | 2 kg |
Croquetas para perro senior | 4 kg |
Alimento húmedo para perro | lata 374 g | R
Premios para perro | 200 g | R
Hueso de carnaza | 3 pzas |
Croquetas para gato adulto | 3 kg | R
Croquetas para gatito | 1.5 kg |
Alimento húmedo para gato | sobre 85 g | R
Arena para gato | 10 kg | R
Bolsas para heces biodegradables | 120 pzas | R
Champú para perro | 500 ml |
Antipulgas en pipeta | pieza |
Collar antipulgas | pieza |
Tapetes entrenadores | 30 pzas |
Correa | pieza |
Plato para mascota | pieza |
Juguete para perro | pieza |
Alimento para peces | 50 g |
Alimento para aves | 1 kg |
"""),
("Ferretería y hogar básico", "Para no salir del fraccionamiento por un foco.", """
Pilas AA | 4 pzas | R
Pilas AAA | 4 pzas | R
Pila 9 V | pieza |
Pila de botón CR2032 | 2 pzas | R
Pilas recargables AA con cargador | juego | L
Foco LED cálido 9 W | pieza | R
Foco LED cálido 12 W | pieza | R
Foco LED tipo vela | pieza |
Foco LED para exterior | pieza |
Extensión eléctrica | 3 m | R
Multicontacto con supresor | pieza |
Adaptador de clavija | pieza |
Cable USB-C | 1 m | R
Cable Lightning | 1 m | R
Cargador de pared USB | pieza | R
Batería portátil | pieza |
Audífonos básicos | pieza |
Linterna LED | pieza |
Cinta adhesiva transparente | pieza | R
Cinta canela | pieza |
Cinta de aislar | pieza |
Cinta doble cara | pieza |
Pegamento instantáneo | pieza | R
Silicón para sellar | pieza |
Juego de desarmadores | juego |
Martillo | pieza |
Clavos y taquetes surtidos | paquete |
Candado | pieza |
Lubricante en aerosol | 100 ml |
Fusibles y pastillas térmicas básicas | pieza |
Filtro para aire acondicionado | pieza | L
Detector de humo | pieza | L
Extintor chico para cocina | pieza | L
Velas y veladoras | 4 pzas | R
"""),
("Papelería y escuela", "", """
Cuaderno profesional | pieza | R
Cuaderno de dibujo | pieza |
Hojas blancas tamaño carta | 500 pzas | R
Lápices | 10 pzas | R
Plumas | 4 pzas | R
Colores de madera | 24 pzas | R
Crayones | 24 pzas |
Plumones lavables | 12 pzas |
Marcador permanente | pieza |
Sacapuntas y goma | juego | R
Tijeras escolares | pieza |
Lápiz adhesivo | pieza | R
Regla y juego de geometría | juego |
Cartulina | pieza | R
Papel para envolver | pieza |
Sobres | 10 pzas |
Calculadora básica | pieza |
Plastilina | 10 barras |
Tarjetas de felicitación | pieza |
"""),
("Jardín, alberca y asador", "", """
Carbón vegetal | 3 kg | R
Carbón vegetal | 8 kg | R
Leña de mezquite | atado | R
Leña de nogal | atado |
Encendedor de carbón | 500 ml | R
Pastillas para encender | 24 pzas |
Parrilla desechable | pieza |
Cepillo para parrilla | pieza |
Pinzas para asar | pieza |
Sal de grano para asar | 1 kg | R
Cloro para alberca en tabletas | 1 kg | R
Tiras para medir el agua de la alberca | 50 pzas |
Alguicida | 1 L |
Fertilizante para pasto | 2 kg |
Tierra para maceta | 5 kg |
Semillas de hortaliza | sobre | L
Manguera | 15 m |
Guantes de jardín | par |
Repelente para exterior (citronela) | pieza |
Flotador y goggles para alberca | pieza |
"""),
("Deporte y bienestar", "Para la pista, el gimnasio y la alberca del club.", """
Banda elástica de resistencia | juego | L
Tapete para yoga | pieza | L
Cuerda para saltar | pieza | L
Rodillo de espuma | pieza | L
Pelotas de tenis | 3 pzas |
Pelotas de pádel | 3 pzas | R
Overgrip para raqueta | 3 pzas |
Balón de futbol | pieza |
Gorra para nadar | pieza |
Calcetas deportivas | 3 pares |
Gorra y visera con protección solar | pieza | L
Toalla deportiva de microfibra | pieza |
Báscula de baño | pieza | L
"""),
("Servicios en el mostrador", "Lo que hace que la tienda resuelva y no solo venda.", """
Entrega a domicilio dentro del fraccionamiento en carrito eléctrico | pedido | R
Pedido por la app o por WhatsApp, con lista guardada | pedido | R
Despensa recurrente semanal (se surte sola) | suscripción | RL
Canasta de fruta y verdura de la semana | suscripción | RL
Recarga y cambio de garrafón a domicilio | pieza | RL
Lockers de paquetería y recepción de envíos | servicio | R
Recargas de celular y pago de servicios | servicio | R
Tintorería y lavandería (recepción y entrega) | servicio |
Llaves, copias y pilas de reloj | servicio |
Tanque de gas para asador (intercambio) | pieza |
Flores del día | ramo |
Toma de presión y glucosa en el mostrador de farmacia | servicio | L
"""),
]
def surtido():
    """[(categoría, nota, [(producto, presentación, marcas)])]"""
    out = []
    for cat, nota, txt in SURTIDO:
        items = []
        for ln in txt.strip().splitlines():
            p = [x.strip() for x in ln.split("|")]
            items.append((p[0], p[1] if len(p) > 1 else "", p[2] if len(p) > 2 else ""))
        out.append((cat, nota, items))
    return out
if __name__ == "__main__":
    S = surtido(); n = sum(len(i) for _, _, i in S); nombres = [a + "|" + b for _, _, i in S for a, b, _ in i]
    print(len(S), "pasillos,", n, "productos · R:", sum(1 for _, _, i in S for x in i if "R" in x[2]), "· L:", sum(1 for _, _, i in S for x in i if "L" in x[2]), "· M:", sum(1 for _, _, i in S for x in i if "M" in x[2]))
    print("repetidos:", sorted({x for x in nombres if nombres.count(x) > 1}))
    for c, _, i in S: print(f"  {len(i):3d} {c}")

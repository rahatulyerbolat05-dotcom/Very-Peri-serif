# Как включить кернинг и подстройку букв

В Regular буквы меняют углы под соседей, а расстояние между уступающей и главной частью почти везде одно.
За это отвечают две функции: контекстные варианты (`calt`) и кернинг (`kern`). Если их выключить, буквы не слипнутся,
но углы будут стандартные, а просветы неровные.

## Быстрая проверка

Набрать «КН КО кн тт» в Regular, 72 пункта.

![Функции выключены и включены](img/programs-check.svg)

Когда всё включено, у К перед Н стопа острая и смотрит вправо, перед О она плоская. У «тт» плечи навстречу друг другу короче.

## Где включать

Названия даны по английскому интерфейсу. В русском они могут звучать чуть иначе.

| Программа | Кернинг | Контекстные варианты | Проверено на 1.128 |
|---|---|---|---|
| Word | `Ctrl+D`, вкладка Advanced, галочка Kerning for fonts, порог 8 пунктов | там же, раздел OpenType Features, галочка Use Contextual Alternates | нет |
| InDesign | панель Character, кернинг Metrics | меню панели Character, OpenType, Contextual Alternates | нет |
| Illustrator | панель Character, кернинг Auto | Window, Type, OpenType, Contextual Alternates | нет |
| Figma | Type settings, включён с самого начала | Type settings, Details, Letterforms, Contextual alternates | нет |
| LibreOffice | включён с самого начала | включены с самого начала | да, Linux |
| Сайт | включён с самого начала | включены, пока `letter-spacing` равен нулю | да, Chromium на Linux |

- Word: по умолчанию обе функции выключены. Чтобы не включать их каждый раз, их можно записать в стиль абзаца.
  Кернинг мельче 8 пунктов Word не применяет.
- InDesign и Illustrator: вариант кернинга Optical не подходит, он считает расстояния сам и не видит правил шрифта.
- Ставить TTF. В OTF нет экранных подсказок, на обычном экране Windows мелкий текст будет мягче.

## Сайт

```css
.title {
  font-family: "Very Peri Serif", serif;
}
.title-wide {
  font-family: "Very Peri Serif", serif;
  letter-spacing: 0.02em;
  font-feature-settings: "calt" 1;
}
```

Любой `letter-spacing`, кроме нуля, выключает в Chromium подстройку букв и лигатуры. Возвращает подстройку только
`font-feature-settings: "calt" 1`. Строка `font-variant-ligatures: contextual` её не возвращает.
`text-rendering: optimizeSpeed` и `font-variant-ligatures: none` тоже выключают подстройку.

## Крупные заголовки

Семейство **Very Peri Serif VF** из `fonts/variable` ставится рядом с обычным. Ось Optical Size (`opsz`) идёт от 36 до 144:
36 это обычный рисунок, 144 с более тонкими линиями. В браузере она работает сама, когда кегль больше 36 px.
Закрепить обычный рисунок: `font-variation-settings: "opsz" 36`.

## Наборы

| Набор | Regular | Italic |
|---|---|---|
| `ss01` | а с е ё в другом рисунке | то же |
| `ss02` | | д с выносом вверх |
| `ss03` | | печатная т |
| `ss04` | | печатные г и ғ |
| `ss05` | | к и ж с выносом |
| `ss06` | | э в другом рисунке |
| `ss07` | печатная д | |
| `ss08` | трёхногая т | |
| `ss09` | прежние угловые хвосты қ ң ц щ | |
| `ss10` | | прежняя диагональная л |
| `ss11` | прямые формы строчных | |

В окне Word можно выбрать только один набор за раз.

## Откуда сведения

- Word: [справка Microsoft](https://support.microsoft.com/en-us/word/font-advanced-settings).
- Illustrator: [справка Adobe](https://helpx.adobe.com/illustrator/desktop/design-with-text/special-characters-glyphs/opentype-panel-overview.html).
- InDesign: [справка Adobe](https://helpx.adobe.com/indesign/desktop/fonts/opentype-font-attributes.html).
- Figma: [гид type.today](https://type.today/ru/journal/uiuxtypography).
- LibreOffice и Chromium: проверено на файлах 1.128. Остальные программы не проверялись ни на одном выпуске.

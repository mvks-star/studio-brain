---
type: code
tags: [code, luau]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-ui-motion/kit/UIMotion/init.luau"
lines: 63
---
> Код из `rstudio-skills/roblox-ui-motion/kit/UIMotion/init.luau` (2026-12-06, 62ff3a5, 63 строк). Карточка: [[roblox-ui-motion]] · Репозиторий: [[rstudio-skills]]

```lua
--[[
	UIMotion: всё движение UI в одном месте. Клиентский модуль (использует PlayerGui).

	  UIMotion.Tween    — базовые твины с пресетами, один общий цикл анимаций и СЛОИ
	                      масштаба/поворота (hover, press, pop, open... не дерутся за один UIScale)
	  UIMotion.Windows  — окна: регистрация по имени, Open / Close / Toggle, группы, стили
	  UIMotion.Buttons  — hover / press / click эффекты для ВСЕХ кнопок (бывший UIEffects)
	  UIMotion.Numbers  — счётчики с попом и цветом, летящие "+$500", прогресс-бары
	  UIMotion.Effects  — конфетти 360°, вспышка, волна, блик, тряска, пульс, автовращение
	                      лучей и 3D-превью (только пока они видны на экране)
	  UIMotion.Gradient — бегущая радуга / вращение / блик любого UIGradient (Scroll, Spin, Sweep)
	  UIMotion.Layout   — AutoFit: CanvasSize ScrollingFrame'а всегда по содержимому

	UIMotion.Start() — один раз на клиенте (делает UIEffects:Init): подключает кнопки и
	авто-эффекты по атрибутам во всём PlayerGui. Повторный вызов ничего не делает.

	АТРИБУТЫ (можно ставить прямо в Studio):
	  HoverStyle = "Bounce,Shine"   на кнопке — стили наведения/нажатия (см. Buttons)
	  Spin = 20                      крутится N градусов/сек (лучи)
	  Pulse = 0.08                   "дышит" масштабом (значки "!", важные кнопки)
	  Wobble = 6                     покачивается на N градусов (стикеры "OP")
	  Turntable = 25                 на ViewportFrame — медленно вращает модель внутри
	  UIWindow = "CrateFrame"        имя окна для Windows.Get / Open (ставит UIKit.Panel)
	  AutoFit = true                 на ScrollingFrame — CanvasSize по содержимому (число = запас px)
	  GradientScroll = "Right"       на UIGradient — цвета бегут (+ GradientSpeed, GradientColors = "Rainbow")
	  GradientSpin = 90              на UIGradient — крутится N градусов/сек
	  GradientSweep = "Right"        на UIGradient — блик проходит по объекту
	Все авто-эффекты работают только пока объект реально виден (окно открыто).
]]
local UIMotion = {}

UIMotion.Tween = require(script.Tween)
UIMotion.Effects = require(script.Effects)
UIMotion.Numbers = require(script.Numbers)
UIMotion.Buttons = require(script.Buttons)
UIMotion.Windows = require(script.Windows)
UIMotion.Gradient = require(script.Gradient)
UIMotion.Layout = require(script.Layout)

local started = false

function UIMotion.Start()
	if started then
		return
	end
	started = true
	UIMotion.Buttons.WatchPlayerGui()
	UIMotion.Effects.WatchPlayerGui()
	UIMotion.Gradient.WatchPlayerGui()
	UIMotion.Layout.WatchPlayerGui()
end

-- Короткие ссылки для частых вызовов.
UIMotion.Open = UIMotion.Windows.Open
UIMotion.Close = UIMotion.Windows.Close
UIMotion.Toggle = UIMotion.Windows.Toggle
UIMotion.Pop = UIMotion.Effects.Pop
UIMotion.Punch = UIMotion.Effects.Punch
UIMotion.Shake = UIMotion.Effects.Shake

return UIMotion
```

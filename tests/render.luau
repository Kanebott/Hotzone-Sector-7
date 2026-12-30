-- Turns the simulated UI into HTML, for a rough look at the screens without Studio. Fonts and emoji differ from Roblox.
local process = require("@lune/process")
local function css(color, transparency)
	local r, g, b = math.floor(color.R * 255 + 0.5), math.floor(color.G * 255 + 0.5), math.floor(color.B * 255 + 0.5)
	return `rgba({r},{g},{b},{1 - (transparency or 0)})`
end
local function length(udim)
	return `calc({udim.Scale * 100}% + {udim.Offset}px)`
end
local function escape(text)
	return (text:gsub("&", "&amp;"):gsub("<", "&lt;"):gsub("\n", "<br>"))
end
local ALIGN = { Left = "flex-start", Center = "center", Right = "flex-end", Top = "flex-start", Bottom = "flex-end" }
local function name(enum, default)
	return if enum then enum.Name else default
end

local render
local images = {} -- asset id -> picture file, when the caller has them
local function children(object)
	local parts = {}
	for index, child in object:GetChildren() do
		if child:IsA("GuiObject") then
			table.insert(parts, render(child, index, object))
		end
	end
	return table.concat(parts)
end

render = function(object, index, parent)
	if not object.Visible then
		return ""
	end
	local style = { "box-sizing:border-box" }
	local function add(text)
		table.insert(style, text)
	end
	local list = parent and parent:FindFirstChildOfClass("UIListLayout")
	local grid = parent and parent:FindFirstChildOfClass("UIGridLayout")
	if grid then
		add(`position:relative;width:{grid.CellSize.X.Offset}px;height:{grid.CellSize.Y.Offset}px;order:{object.LayoutOrder}`)
	else
		add(`width:{length(object.Size.X)};height:{length(object.Size.Y)};flex-shrink:0`)
		if list then
			add(`position:relative;order:{object.LayoutOrder}`)
		else
			add(`position:absolute;left:{length(object.Position.X)};top:{length(object.Position.Y)}`)
		end
	end
	local scale = object:FindFirstChildOfClass("UIScale")
	local anchor = object.AnchorPoint
	-- A UIScale grows from the anchor point.
	local origin = if scale then `{anchor.X * 100}% {anchor.Y * 100}%` else "center"
	add(`transform-origin:{origin}`)
	add(
		`transform:translate({-anchor.X * 100}%,{-anchor.Y * 100}%) rotate({object.Rotation}deg) scale({if scale
			then scale.Scale
			else 1})`
	)
	add(`z-index:{object.ZIndex * 100 + index}`)

	local gradient = object:FindFirstChildOfClass("UIGradient")
	if object.BackgroundTransparency < 1 then
		if gradient and gradient.Transparency then
			local stops = {}
			for _, key in gradient.Transparency.Keypoints do
				table.insert(stops, `{css(object.BackgroundColor3, key.Value)} {key.Time * 100}%`)
			end
			add(`background:linear-gradient({(gradient.Rotation or 0) + 90}deg,{table.concat(stops, ",")})`)
		elseif gradient and gradient.Color then
			local from, to = gradient.Color.Keypoints[1].Value, gradient.Color.Keypoints[2].Value
			add(`background:linear-gradient({gradient.Rotation + 90}deg,{css(from)},{css(to)})`)
		else
			add(`background:{css(object.BackgroundColor3, object.BackgroundTransparency)}`)
		end
	end
	local corner = object:FindFirstChildOfClass("UICorner")
	if corner then
		add(`border-radius:{if corner.CornerRadius.Scale > 0 then "50%" else `{corner.CornerRadius.Offset}px`}`)
	end
	local textStroke = ""
	for _, stroke in object:GetChildren() do
		if stroke.ClassName == "UIStroke" then
			if stroke.ApplyStrokeMode or object.ClassName == "Frame" then
				add(`box-shadow:0 0 0 {stroke.Thickness}px {css(stroke.Color, stroke.Transparency)}`)
			else
				textStroke = `;-webkit-text-stroke:{stroke.Thickness * 2}px {css(stroke.Color)};paint-order:stroke fill`
			end
		end
	end
	if object.ClipsDescendants or object.ClassName == "ScrollingFrame" or object.ClassName == "CanvasGroup" then
		add("overflow:hidden")
	end

	-- The menu atlases, when the preview is run with their folder (ids 1, 2 and 3 stand for the three of them).
	local atlas = process.env.ATLAS_DIR
	if object.ClassName == "ImageLabel" and atlas and (tonumber(object.Image:match("%d+")) or 0) <= 3 then
		local file = `{atlas}/HZ_Menu_{({ "Items", "Weapons", "Art" })[tonumber(object.Image:match("%d+"))]}.png`
		local offset, size = object.ImageRectOffset, object.ImageRectSize
		local sx, sy = object.Size.X.Offset / size.X, object.Size.Y.Offset / size.Y
		local sheet = `url('file://{file}') {-offset.X * sx}px {-offset.Y * sy}px / {1024 * sx}px {1024 * sy}px no-repeat`
		local tint = object.ImageColor3
		if tint and tint.G < 0.99 then
			add(`background:{css(tint)};-webkit-mask:{sheet}`)
		else
			add(`background:{sheet}`)
		end
	end

	local inner_icon = ""
	-- The HUD pictures, when run with their folder: ids 4, 5 and 6 are PanelFill, PanelLines and Icons.
	local hud = process.env.HUD_DIR
	if object.ClassName == "ImageLabel" and hud then
		local id = tonumber(object.Image:match("%d+"))
		if id == 4 or id == 5 then
			local file = `{hud}/HZ_Hud_Panel{if id == 4 then "Fill" else "Lines"}.png`
			local tint = if object.ImageColor3 then css(object.ImageColor3) else "white"
			local fade = object:FindFirstChildOfClass("UIGradient")
			local alpha = 1 - (object.ImageTransparency or 0)
			if fade and fade.Transparency then
				alpha = 1 - (fade.Transparency.Keypoints[1].Value + fade.Transparency.Keypoints[2].Value) / 2
			end
			add(`opacity:{alpha};background:{tint};-webkit-mask-box-image:url('file://{file}') 108 / {108 * object.SliceScale}px stretch`)
		elseif id == 6 then
			local offset = object.ImageRectOffset
			local width, height = object.Parent.Size, object.Size
			-- The picture fills a button (a face, then the button that has the size) or the Fire button itself.
			local holder = if width.X.Offset > 0 then object.Parent else object.Parent.Parent
			local wide = if height.X.Scale == 0 then height.X.Offset else holder.Size.X.Offset * height.X.Scale + height.X.Offset
			local tall = if height.Y.Scale == 0 then height.Y.Offset else holder.Size.Y.Offset * height.Y.Scale + height.Y.Offset
			local box = math.min(wide, tall)
			inner_icon = `<div style="position:absolute;left:50%;top:50%;width:{box}px;height:{box}px;margin:{-box / 2}px;opacity:{1 - (object.ImageTransparency or 0)};background:url('file://{hud}/HZ_Hud_Icons.png') {-offset.X / 204 * box}px {-offset.Y / 204 * box}px / {5 * box}px {4 * box}px"></div>`
		end
	end

	local text = ""
	if object.ClassName == "ImageLabel" and images[object.Image] and object.ImageRectSize and object.ImageRectSize.X > 0 then
		local from, cut = object.ImageRectOffset, object.ImageRectSize
		text = `<svg viewBox="{from.X} {from.Y} {cut.X} {cut.Y}" style="position:absolute;width:100%;height:100%;opacity:{1 - (object.ImageTransparency or 0)}"><image href="{images[object.Image]}" width="1024" height="1024"/></svg>`
	elseif object.ClassName == "ImageLabel" and images[object.Image] then
		local tint = if object.ImageColor3 then object.ImageColor3.R else 1
		text = `<img src="{images[object.Image]}" style="position:absolute;width:100%;height:100%;opacity:{1 - (object.ImageTransparency or 0)};filter:brightness({tint})">`
	end
	if object.Text ~= "" and (object.ClassName == "TextLabel" or object.ClassName == "TextButton" or object.ClassName == "TextBox") then
		local x = ALIGN[name(object.TextXAlignment, "Center")]
		local y = ALIGN[name(object.TextYAlignment, "Center")]
		local align = name(object.TextXAlignment, "Center"):lower()
		text = `<div style="position:absolute;inset:0;display:flex;justify-content:{x};align-items:{y};text-align:{align};`
			.. `font-size:{object.TextSize}px;{if object.FontFace then "font-family:'Roboto Condensed','DejaVu Sans',sans-serif;font-weight:600;" else ""}line-height:1.15;color:{css(object.TextColor3)}{textStroke};white-space:{if object.TextWrapped == false then "nowrap" else "normal"}"><span>{escape(object.Text)}</span></div>`
	end

	if object.ClassName == "ViewportFrame" then
		-- PREVIEW_ART: a folder with <ItemId>.png for things the game draws in 3D
		text = `<img src="{process.env.PREVIEW_ART or "."}/{object.Name}.png" style="width:100%;height:100%;object-fit:contain">`
	end
	local inner = inner_icon .. children(object)
	local ownList = object:FindFirstChildOfClass("UIListLayout")
	local ownGrid = object:FindFirstChildOfClass("UIGridLayout")
	if ownList or ownGrid then
		local flex = "position:absolute;inset:0;display:flex;"
		if ownGrid then
			flex ..= `flex-wrap:wrap;align-content:flex-start;gap:{ownGrid.CellPadding.Y.Offset}px {ownGrid.CellPadding.X.Offset}px;`
		else
			local horizontal = name(ownList.FillDirection, "Vertical") == "Horizontal"
			local main = if horizontal then ownList.HorizontalAlignment else ownList.VerticalAlignment
			local cross = if horizontal then ownList.VerticalAlignment else ownList.HorizontalAlignment
			flex ..= `flex-direction:{if horizontal then "row" else "column"};gap:{if ownList.Padding then ownList.Padding.Offset else 0}px;`
				.. `justify-content:{ALIGN[name(main, "Left")]};align-items:{ALIGN[name(cross, "Left")]};`
		end
		local padding = object:FindFirstChildOfClass("UIPadding")
		if padding then
			local function side(key)
				return if padding[key] then padding[key].Offset else 0
			end
			flex ..= `padding:{side("PaddingTop")}px {side("PaddingRight")}px {side("PaddingBottom")}px {side("PaddingLeft")}px;`
		end
		inner = `<div style="{flex}">{inner}</div>`
	end
	return `<div style="{table.concat(style, ";")}">{text}{inner}</div>`
end

return function(playerGui, viewport, pictures)
	images = pictures or {}
	local screens = {}
	for index, gui in playerGui:GetChildren() do
		if gui.Enabled and gui.ClassName == "ScreenGui" then
			table.insert(
				screens,
				`<div style="position:absolute;inset:0;z-index:{gui.DisplayOrder * 100 + index}">{children(gui)}</div>`
			)
		end
	end
	return `<!DOCTYPE html><meta charset="utf-8"><body style="margin:0;font-family:'Roboto Condensed',Montserrat,Poppins,'DejaVu Sans',sans-serif;font-weight:800">`
		.. `<div style="position:relative;width:{viewport.X}px;height:{viewport.Y}px;overflow:hidden;background:linear-gradient(#b98a5a,#5b5344 55%,#3a3a35)">{table.concat(screens)}</div>`
end

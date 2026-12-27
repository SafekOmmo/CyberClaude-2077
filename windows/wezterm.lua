-- CyberClaude for WezTerm on Windows. install.ps1 makes a ~/.wezterm.lua that loads this file.
-- With a config of your own, add this before its `return config`:
--
--   dofile([[C:\path\to\CyberClaude-2077\windows\wezterm.lua]]).apply(config, [[C:\path\to\CyberClaude-2077]])
--
-- Colors and switches come from windows/generated/cyberclaude.lua, which `cyber` rewrites;
-- WezTerm notices and reloads by itself.
local wezterm = require 'wezterm'
local act = wezterm.action
local M = {}

local RED, DEEP, CYAN, YELLOW, GREY = '#C5003C', '#880425', '#55EAD4', '#F3E600', '#7A7F90'
local BAR, CARD, CARD_ON, TEXT_OFF = '#0E0508', '#1D0A10', '#42101E', '#5E8A86'

-- ---- helpers ------------------------------------------------------------------------

-- the pane's folder as C:/a/b, or nil
local function folder_of(pane)
  -- tab titles get a snapshot of the pane, keys get the pane itself; asking either for a field it lacks is an error
  local ok, cwd = pcall(function() return pane.current_working_dir end)
  if not ok then cwd = pane:get_current_working_dir() end
  if not cwd then return nil end
  local path = type(cwd) == 'string' and cwd:gsub('^file://[^/]*', '') or cwd.file_path
  if not path then return nil end
  return (path:gsub('\\', '/'):gsub('^/(%a:)', '%1'):gsub('(.)/+$', '%1'))
end

-- the git branch of a folder, from .git/HEAD in it or above it (looked up again every 3 seconds)
local branches = {}
local function branch_of(folder)
  if not folder or folder:match('^//') then return nil end   -- never wait for a network drive
  local now, hit = os.time(), branches[folder]
  if hit and now - hit.at < 3 then return hit.name end
  local name
  local dir = folder
  for _ = 1, 30 do
    local f = io.open(dir .. '/.git/HEAD', 'r')
    if f then
      local head = f:read('*l') or ''
      f:close()
      name = head:match('^ref: refs/heads/(.+)$') or head:sub(1, 7)
      break
    end
    local up = dir:match('^(.*)/[^/]+$')
    if not up or up == dir then break end
    dir = up
  end
  branches[folder] = { at = now, name = name }
  return name
end

-- what Claude is doing, from the mark it puts at the front of the title: a spinner or a star
local function claude_state(pane)
  if (pane.user_vars or {}).cyber_cmd ~= 'claude' then return nil end
  local ok, first = pcall(utf8.codepoint, pane.title or '', 1)
  if not ok then return nil end
  if first >= 0x2800 and first <= 0x28FF then return 'working' end
  if first == 0x2733 then return 'ready' end
  return nil
end

-- how many seconds the pane's command has been running, once that's 3 or more
local function busy_for(pane)
  local since = tonumber((pane.user_vars or {}).cyber_busy or '')
  local took = since and os.time() - since or 0
  return took >= 3 and took or nil
end

local function url_path(path)
  return (path:gsub('\\', '/'):gsub('[^%w%-%._~/:]', function(c) return string.format('%%%02X', c:byte()) end))
end

-- ---- the config ---------------------------------------------------------------------

function M.apply(config, home)
  local made = home .. '/windows/generated/cyberclaude.lua'
  wezterm.add_to_config_reload_watch_list(made)
  local s = dofile(made)

  config.default_prog = { s.shell, '-NoLogo' }
  config.colors = {
    foreground = s.foreground, background = s.background,
    cursor_bg = s.cursor_bg, cursor_fg = s.cursor_fg, cursor_border = s.cursor_bg,
    selection_bg = s.selection_bg, selection_fg = s.selection_fg,
    ansi = s.ansi, brights = s.brights,
    split = RED,
    quick_select_label_bg = { Color = YELLOW }, quick_select_label_fg = { Color = '#0B0B10' },
    quick_select_match_bg = { Color = '#1A1A24' }, quick_select_match_fg = { Color = CYAN },
    tab_bar = {
      background = BAR,
      new_tab = { bg_color = BAR, fg_color = TEXT_OFF },
      new_tab_hover = { bg_color = CARD_ON, fg_color = CYAN },
    },
  }

  -- font: like the Mac profiles, no ligatures, no transparency. WezTerm brings JetBrains Mono and the icons itself.
  config.font = wezterm.font 'JetBrains Mono'
  config.font_size = 11.5
  config.harfbuzz_features = { 'calt=0', 'clig=0', 'liga=0' }
  config.window_padding = { left = 10, right = 10, top = 6, bottom = 6 }
  config.scrollback_lines = 10000
  config.default_cursor_style = 'SteadyBlock'
  config.audible_bell = 'Disabled'
  config.inactive_pane_hsb = { saturation = 0.9, brightness = 0.7 }
  config.initial_cols, config.initial_rows = 120, 32

  if s.backdrop ~= 'off' then
    config.background = {
      { source = { Color = s.background }, width = '100%', height = '100%' },
      { source = { File = home .. '/iterm/backdrop-' .. s.backdrop .. '.png' }, width = '100%', height = '100%',
        repeat_x = 'NoRepeat', repeat_y = 'NoRepeat', opacity = 0.25 },
    }
  end

  -- tabs: number, name, git branch, what Claude is doing; dark red while something runs
  config.use_fancy_tab_bar = false
  config.hide_tab_bar_if_only_one_tab = false
  config.tab_bar_at_bottom = s.tabbar == 'bottom'
  config.tab_max_width = 44
  config.status_update_interval = 1000

  wezterm.on('format-tab-title', function(tab, _, _, _, hover, max_width)
    local pane = tab.active_pane
    local claude, busy = claude_state(pane), busy_for(pane)
    local red = s.tabcolor and (claude == 'working' or busy ~= nil)
    local bg = red and (tab.is_active and RED or DEEP) or (tab.is_active or hover) and CARD_ON or CARD
    local fg = red and '#F2F6F8' or tab.is_active and CYAN or TEXT_OFF

    local folder = folder_of(pane)
    local name = tab.tab_title ~= '' and tab.tab_title or pane.title
    if name == '' then name = folder and folder:match('([^/]+)$') or 'shell' end
    local branch = branch_of(folder)
    local tail = (branch and '  ' .. wezterm.truncate_right(branch, 14) or '')
      .. (claude == 'working' and ' ●' or claude == 'ready' and ' ✔' or '')
    local number = ' ' .. (tab.tab_index + 1) .. ' '
    local room = max_width - wezterm.column_width(number .. tail) - 2
    return {
      { Background = { Color = bg } }, { Foreground = { Color = YELLOW } }, { Text = number },
      { Attribute = { Intensity = tab.is_active and 'Bold' or 'Normal' } },
      { Foreground = { Color = fg } }, { Text = wezterm.truncate_right(name, math.max(4, room)) },
      { Attribute = { Intensity = 'Normal' } },
      { Foreground = { Color = red and '#F2F6F8' or GREY } }, { Text = tail .. ' ' },
      { Background = { Color = BAR } }, { Text = ' ' },
    }
  end)

  -- right end of the bar: how long the longest-running command in this window's tabs has been going.
  -- It changes every second, which also makes WezTerm redraw the tabs, so they turn red on time.
  wezterm.on('update-status', function(window)
    local took
    local mux = window:mux_window()
    for _, tab in ipairs(mux and mux:tabs() or {}) do
      for _, p in ipairs(tab:panes()) do
        local t = busy_for({ user_vars = p:get_user_vars() })
        if t and t > (took or 0) then took = t end
      end
    end
    local text = ''
    if took then text = took < 60 and took .. 's' or string.format('%dm %02ds', took // 60, took % 60) end
    window:set_right_status(took and wezterm.format {
      { Background = { Color = BAR } }, { Foreground = { Color = RED } }, { Text = '● ' },
      { Foreground = { Color = GREY } }, { Text = text .. ' ' },
    } or '')
  end)

  -- keys
  local function open_error(window, pane)
    local file, line = window:get_selection_text_for_pane(pane):match('^(.-):(%d+)')
    if not file then return end
    if not file:match('^%a:') then
      local folder = folder_of(pane)
      if not folder then return end
      file = folder .. '/' .. file
    end
    wezterm.open_with('vscode://file/' .. url_path(file) .. ':' .. line)
  end
  local keys = {
    -- split panes
    { key = 'd', mods = 'CTRL|SHIFT', action = act.SplitHorizontal { domain = 'CurrentPaneDomain' } },
    { key = 'd', mods = 'CTRL|SHIFT|ALT', action = act.SplitVertical { domain = 'CurrentPaneDomain' } },
    { key = 'LeftArrow', mods = 'ALT', action = act.ActivatePaneDirection 'Left' },
    { key = 'RightArrow', mods = 'ALT', action = act.ActivatePaneDirection 'Right' },
    { key = 'UpArrow', mods = 'ALT', action = act.ActivatePaneDirection 'Up' },
    { key = 'DownArrow', mods = 'ALT', action = act.ActivatePaneDirection 'Down' },
    { key = 'LeftArrow', mods = 'CTRL|ALT', action = act.AdjustPaneSize { 'Left', 3 } },
    { key = 'RightArrow', mods = 'CTRL|ALT', action = act.AdjustPaneSize { 'Right', 3 } },
    { key = 'Enter', mods = 'CTRL|SHIFT', action = act.TogglePaneZoomState },
    { key = 'w', mods = 'CTRL|SHIFT', action = act.CloseCurrentPane { confirm = true } },
    -- tabs (Ctrl+Shift+T opens one in the same folder: WezTerm's own)
    { key = 'i', mods = 'CTRL|SHIFT', action = act.PromptInputLine {
      description = 'Tab name (empty = automatic):',
      action = wezterm.action_callback(function(window, _, line)
        if line then window:active_tab():set_title(line) end
      end) } },
    { key = 'PageUp', mods = 'CTRL|SHIFT', action = act.MoveTabRelative(-1) },
    { key = 'PageDown', mods = 'CTRL|SHIFT', action = act.MoveTabRelative(1) },
    -- jump between prompts
    { key = 'UpArrow', mods = 'CTRL|SHIFT', action = act.ScrollToPrompt(-1) },
    { key = 'DownArrow', mods = 'CTRL|SHIFT', action = act.ScrollToPrompt(1) },
    -- letters on everything that matches: type one to open a link / open an error in VS Code / copy a path or git hash
    { key = 'e', mods = 'CTRL|SHIFT', action = act.QuickSelectArgs {
      label = 'open link', patterns = { [=[https?://[^\s"'<>)\]]+]=] },
      action = wezterm.action_callback(function(window, pane)
        wezterm.open_with(window:get_selection_text_for_pane(pane))
      end) } },
    { key = 'l', mods = 'CTRL|SHIFT', action = act.QuickSelectArgs {
      label = 'open in VS Code', patterns = { [[(?:[A-Za-z]:)?[\w./\\-]+\.\w+:\d+]] },
      action = wezterm.action_callback(open_error) } },
    { key = 'e', mods = 'CTRL|ALT', action = act.QuickSelectArgs {
      label = 'copy path', patterns = { [[(?:[A-Za-z]:|\.{0,2})[\\/][\w.\\/-]+]] } } },
    { key = 'h', mods = 'CTRL|ALT', action = act.QuickSelectArgs { label = 'copy git hash', patterns = { [[\b[0-9a-f]{7,40}\b]] } } },
    -- Windows habits: Ctrl+V pastes, Ctrl+C copies when something is selected (otherwise it still stops the command)
    { key = 'v', mods = 'CTRL', action = act.PasteFrom 'Clipboard' },
    { key = 'c', mods = 'CTRL', action = wezterm.action_callback(function(window, pane)
      if window:get_selection_text_for_pane(pane) ~= '' then
        window:perform_action(act.CopyTo 'Clipboard', pane)
        window:perform_action(act.ClearSelection, pane)
      else
        window:perform_action(act.SendKey { key = 'c', mods = 'CTRL' }, pane)
      end
    end) },
    -- Shift+Enter: a new line in Claude's prompt
    { key = 'Enter', mods = 'SHIFT', action = act.SendString '\x1b\r' },
  }
  for i = 1, 9 do
    table.insert(keys, { key = tostring(i), mods = 'ALT', action = act.ActivateTab(i - 1) })
  end
  config.keys = config.keys or {}
  for _, k in ipairs(keys) do table.insert(config.keys, k) end
  return config
end

return M

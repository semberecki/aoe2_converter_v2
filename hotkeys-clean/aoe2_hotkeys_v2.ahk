; =============================================================================
;  AoE2 DE hotkeys - AutoHotkey v2
;
;  The AutoHotkey v2 version of aoe2_hotkeys.ahk (v1.1), for trying out v2:
;  the same hotkeys, made in the same order, sending the same keys. Run one of
;  the two, not both.
;
;  How it differs from the v1 file:
;  - SendMode Event and CoordMode Mouse Window, v1's defaults, are set below:
;    v2 would send with SendInput and measure the mouse in the client area.
;  - A v2 hotkey is a function, and a variable a function assigns is its own
;    unless declared global, so what the hotkeys change is kept in one object,
;    state. SendOnce takes the name of its flag.
;  - #SuspendExempt instead of Suspend Permit (v2 has no Permit).
;  - Space+LWin and CapsLock+LWin hide the Win key's release from Windows
;    themselves (vk07, as ~LWin does): v2 no longer does it for a hotkey whose
;    second key is LWin, and in the key tests the Search menu opened.
;  - SincePriorHotkey() gives v1's -1 where v2's A_TimeSincePriorHotkey is "".
;  - The debug timer is UpdateDebugTooltip: in v2 a function cannot have the
;    name of a variable (showDebugTooltip).
;
;  The hotkeys work only while the game is the active window (the AoE2 group
;  under Settings). Whenever another window is active they are suspended - the
;  tray icon shows an S - and other programs get every key untouched, except
;  CapsLock, which is Ctrl there. Switching to the game turns them back on
;  within 0.1 s.
;
;  This replaces caps.ahk (CapsLock::Ctrl) too: do not run both. A caps.ahk
;  started after this script would take CapsLock first, also in the game.
;
;  Written for the in-game hotkey profile HOTKEYS-CIC-35, where:
;    Q patrol, R attack move, E follow, A aggressive, S defensive, D stand ground,
;    Z line, C staggered, Space go to selected, ` next idle villager,
;    Ctrl+` next idle military unit, Tab select all town centers,
;    Ctrl+Tab go to town center, N select group N, Alt+N create group N,
;    Ctrl+N select group N+10, Ctrl+Alt+N create group N+10,
;    Ctrl+Alt+Shift+N select & center group N+10,
;    Ctrl+letter select all of a building type, Ctrl+Shift+letter go to it.
;
;  What the keys do
;    Space tap ...................... Space (go to selected), sent on release so
;                                     that Space can be held as a modifier
;    1-0, F1-F5 or Tab, then Space .. Space sent at once (within tapMs)
;    Space or CapsLock + letter ..... Ctrl+letter; with Shift: Ctrl+Shift+letter
;                                     (q w e r t a s d f g h z x)
;    Space, CapsLock or Ctrl + c v b  Ctrl+letter, Shift ignored
;    Space + 1-0 .................... Ctrl+N (select group N+10)
;    Space + F2, F3, F5 ............. Ctrl+F2, Ctrl+F3, Ctrl+F5
;    ` + 1-0 ........................ Alt+N (create group N); LAlt held: Ctrl+Alt+N
;    CapsLock + 1-0 ................. Ctrl+Alt+N (create group N+10);
;                                     with Shift: Ctrl+Alt+Shift+N
;    ` tap .......................... ` on release (next idle villager)
;    ` + Space, Space + ` ........... Ctrl+` (next idle military unit)
;    Tab ............................ Tab; double tap: Ctrl+Tab
;    Tab + Space, Space + Tab ....... Ctrl+Tab
;    Space + RButton ................ patrol to the cursor (Shift: add a waypoint);
;                                     attack move while CapsLock + Space is held
;    CapsLock + RButton ............. attack move to the cursor (Shift: waypoint)
;                                     These two work after CapsLock was pressed once.
;    LWin + LButton or RButton ...... follow the unit under the cursor
;    Space + LButton ................ on the unit panel: Ctrl+Shift+click; elsewhere,
;                                     if the mouse did not move, a double click
;                                     (Shift held: Shift+double click)
;    CapsLock + LButton ............. Ctrl+click
;    CapsLock + wheel ............... Ctrl+wheel
;    Space + LCtrl, CapsLock + LAlt . default stance + line
;    Space + LAlt ................... default stance + line (repeats while held)
;    Space + LWin, LWin + Space ..... line + stand ground
;    CapsLock + Space ............... stand ground
;    Space + CapsLock ............... default stance
;    CapsLock + LWin ................ staggered
;    LAlt + Space, on release ....... staggered + aggressive
;    LWin alone ..................... does not open the Start menu
;    Alt+F4 ......................... does nothing
;    LAlt + Tab ..................... Alt+Tab
;    CapsLock ....................... never turns caps lock on; caps lock is kept
;                                     off while the game is active
;    CapsLock outside the game ...... Ctrl
;  The stance and formation combinations (except Space + LAlt) and those with
;  Tab or ` send their keys once per hold; the key's auto-repeat does not
;  repeat them.
; =============================================================================

#Requires AutoHotkey v2.0
#SingleInstance Force
ListLines False
SendMode "Event"              ; as in v1: Send is SendEvent, SendInput is said so
CoordMode "Mouse", "Window"   ; as in v1: the unit panel below is in window pixels

; ---- Settings ---------------------------------------------------------------
; The game window. More windows can be added with further GroupAdd lines.
GroupAdd "AoE2", "ahk_exe AoE2DE_s.exe"

defaultStance := "a"  ; stance key of the reset hotkeys: "a" aggressive, "s" defensive
tapMs := 200           ; a tap, a double tap or a group-then-Space within this many ms
clickMargin := 35      ; Space+LButton: moving less than this many pixels = double click

; The unit panel at the bottom of the screen, in pixels of the game window, for
; the "100%, compressed" interface. Space+LButton inside it is a Ctrl+Shift+click.
; Earlier measurements (left-right x top-bottom): 100% 0-2800 x 1850-2150,
; 103% 0-1860 x 1785-2155, 110% 0-1980 x 1760-2150, 115% 0-2070 x 1740-2140,
; 90% 500-1560 x 1860-2100.
panelLeft := 0, panelRight := 2750, panelTop := 1800, panelBottom := 2150

showDebugTooltip := false  ; true: a tooltip with the last key, hotkey and hold flags

; ---- State ------------------------------------------------------------------
state := {
    altHold: false,          ; LAlt is down
    shiftHold: false,        ; a Shift is down
    spaceHold: false,        ; Space is down
    spaceCount: 0,           ; Space key-downs (auto-repeats too) since Space went down
    spaceSentEarly: false,   ; Space was already sent on press, after a group key
    comboRelease: "",        ; keys that release the modifiers a Shift combo keeps down
    keysInitialized: false,  ; CapsLock was pressed once and the RButton hotkeys exist
    mousePressed: false,     ; LButton is down by itself
    clickX: 0, clickY: 0,    ; where Space+LButton went down
    gameActive: false,       ; the game window was active at the last check
    capsCtrl: false,         ; CapsLock went down outside the game and holds Ctrl down
    ; once per hold: set when a combination fires, cleared by its Up hotkey
    tabHold: false, tabSpaceHold: false, spaceTabHold: false,
    tildeSpaceHold: false, spaceTildeHold: false,
    spaceCtrlHold: false, spaceWinHold: false, winSpaceHold: false,
    capsSpaceHold: false, capsAltHold: false, capsWinHold: false, spaceCapsHold: false
}

Suspend true  ; until WatchGameWindow sees the game
SetTimer WatchGameWindow, 100
if showDebugTooltip
    SetTimer UpdateDebugTooltip, 50


; ---- Functions --------------------------------------------------------------

; The key after "&" in a hotkey: "Space & F2" -> "F2", "` & 1" -> "1".
HotkeySuffix(hotkeyName) => SubStr(hotkeyName, InStr(hotkeyName, "&") + 2)

; Milliseconds since the hotkey before the running one; -1 if there was none,
; as in v1 (v2 gives "").
SincePriorHotkey() => A_TimeSincePriorHotkey = "" ? -1 : A_TimeSincePriorHotkey

; Sends modifiers + key, e.g. ("LCtrl LAlt", "1") is Ctrl+Alt+1. While Shift is
; held, RShift is added and all the modifiers stay down until ReleaseCombo(),
; which the key's Up hotkey calls.
PressCombo(mods, key) {
    down := "", up := ""
    Loop Parse mods, " "
        down .= "{" A_LoopField " down}", up := "{" A_LoopField " up}" up
    if state.shiftHold {
        SendInput down "{RShift down}{" key "}"
        state.comboRelease := "{RShift up}" up
    } else
        SendInput down "{" key "}" up
}

ReleaseCombo() {
    if (state.comboRelease != "") {
        SendInput state.comboRelease
        state.comboRelease := ""
    }
}

; Ctrl+key. A Shift held down is lifted while it is sent.
SendCtrl(key) {
    SendInput "{LCtrl down}{" key "}{LCtrl up}"
}

; Sends keys once per hold of a combination: the flag state.<name> is set here,
; and the combination's Up hotkey clears it.
SendOnce(name, keys) {
    if !state.%name% {
        SendInput keys
        state.%name% := true
    }
}

; A unit command key and a left click at the cursor. With Shift: the key twice
; (one was sometimes lost) and a Shift+click, which adds a waypoint. Uses Send,
; not SendInput, for its timing.
CommandClick(key, shift := false) {
    if shift
        Send key key "{LShift down}{LButton}{LShift up}"
    else
        Send key "{LButton}"
}

; End of CapsLock+Space: Space+RButton patrols again.
CapsSpaceRelease() {
    state.capsSpaceHold := false
    Hotkey "Space & RButton", SpaceRButton, "On"
}

; Forgets the keys noted as held: when they were let go outside the game, their
; Up hotkeys did not run, as the hotkeys were suspended.
ResetState() {
    if state.capsSpaceHold
        CapsSpaceRelease()  ; Space+RButton patrols again
    for name in ["altHold", "shiftHold", "spaceHold", "mousePressed", "spaceSentEarly"
            , "tabHold", "tabSpaceHold", "spaceTabHold", "tildeSpaceHold", "spaceTildeHold"
            , "spaceCtrlHold", "spaceWinHold", "winSpaceHold"
            , "capsAltHold", "capsWinHold", "spaceCapsHold"]
        state.%name% := false
    state.spaceCount := 0
}


; ---- Hotkeys ----------------------------------------------------------------
; Where two hotkeys share their last key (Space & q, CapsLock & q), they are
; made in the same order as in the old script: with both first keys held, the
; order decides which one fires.

; Space or CapsLock + letter: Ctrl+letter, with Shift Ctrl+Shift+letter
Space & q::
Space & w::
Space & e::
Space & r::
Space & t::
Space & a::
Space & s::
Space & d::
Space & f::
Space & g::
Space & h::
Space & z::
Space & x::
CapsLock & q::
CapsLock & w::
CapsLock & e::
CapsLock & r::
CapsLock & t::
CapsLock & a::
CapsLock & s::
CapsLock & d::
CapsLock & f::
CapsLock & g::
CapsLock & h::
CapsLock & z::
CapsLock & x::
{
    PressCombo("LCtrl", HotkeySuffix(ThisHotkey))
}

Space & q Up::
Space & w Up::
Space & e Up::
Space & r Up::
Space & t Up::
Space & a Up::
Space & s Up::
Space & d Up::
Space & f Up::
Space & g Up::
Space & h Up::
Space & z Up::
Space & x Up::
CapsLock & q Up::
CapsLock & w Up::
CapsLock & e Up::
CapsLock & r Up::
CapsLock & t Up::
CapsLock & a Up::
CapsLock & s Up::
CapsLock & d Up::
CapsLock & f Up::
CapsLock & g Up::
CapsLock & h Up::
CapsLock & z Up::
CapsLock & x Up::
{
    ReleaseCombo()
}

; CapsLock + 1-0: Ctrl+Alt+N, with Shift Ctrl+Alt+Shift+N
CapsLock & 1::
CapsLock & 2::
CapsLock & 3::
CapsLock & 4::
CapsLock & 5::
CapsLock & 6::
CapsLock & 7::
CapsLock & 8::
CapsLock & 9::
CapsLock & 0::
{
    PressCombo("LCtrl LAlt", HotkeySuffix(ThisHotkey))
}

CapsLock & 1 Up::
CapsLock & 2 Up::
CapsLock & 3 Up::
CapsLock & 4 Up::
CapsLock & 5 Up::
CapsLock & 6 Up::
CapsLock & 7 Up::
CapsLock & 8 Up::
CapsLock & 9 Up::
CapsLock & 0 Up::
{
    ReleaseCombo()
}

; c, v, b: Ctrl+letter, Shift ignored. Ctrl & c also catches AltGr+c (AltGr is
; Ctrl+RAlt), so the Polish c-acute cannot be typed in the game's chat.
Space & c::
Space & v::
Space & b::
CapsLock & c::
CapsLock & v::
CapsLock & b::
Ctrl & c::
Ctrl & v::
Ctrl & b::
{
    SendCtrl(HotkeySuffix(ThisHotkey))
}

; These do nothing; kept so that the keyboard hook treats the keys as before.
Space & c Up::
Space & v Up::
Space & b Up::
CapsLock & c Up::
CapsLock & v Up::
CapsLock & b Up::
Ctrl & c Up::
Ctrl & v Up::
Ctrl & b Up::
{
}

!F4::return  ; Alt+F4 does nothing

; Tab: Tab once per hold, a double tap Ctrl+Tab
Tab:: {
    if (A_PriorHotkey == "Tab Up" && SincePriorHotkey() <= tapMs)
        SendInput "{LCtrl down}{Tab}{LCtrl up}"
    else
        SendOnce("tabHold", "{Tab}")
    if GetKeyState("CapsLock", "T")  ; caps lock got turned on: it locks the keys
        SetCapsLockState "AlwaysOff"
}
Tab Up::state.tabHold := false

~Tab & Space::SendOnce("tabSpaceHold", "{LCtrl down}{Tab}{LCtrl up}")
~Tab & Space Up::state.tabSpaceHold := false
~Space & Tab::SendOnce("spaceTabHold", "{LCtrl down}{Tab}{LCtrl up}")
~Space & Tab Up::state.spaceTabHold := false

; `: sent on release, unless Space is down; with Space: Ctrl+`
`::return
` Up:: {
    if !state.spaceHold
        SendInput "{SC029}"
}
` & Space::SendOnce("tildeSpaceHold", "{LCtrl down}{SC029}{LCtrl up}")
` & Space Up::state.tildeSpaceHold := false
Space & `::SendOnce("spaceTildeHold", "{LCtrl down}{SC029}{LCtrl up}")
Space & ` Up::state.spaceTildeHold := false

; ` + 1-0: Alt+N, with LAlt held Ctrl+Alt+N
` & 1::
` & 2::
` & 3::
` & 4::
` & 5::
` & 6::
` & 7::
` & 8::
` & 9::
` & 0::
{
    if state.altHold
        SendInput "{LCtrl down}{LAlt down}{" HotkeySuffix(ThisHotkey) "}{LAlt up}{LCtrl up}"
    else
        SendInput "{LAlt down}{" HotkeySuffix(ThisHotkey) "}{LAlt up}"
}

; Space + 1-0, F2, F3, F5: Ctrl+key
Space & 1::
Space & 2::
Space & 3::
Space & 4::
Space & 5::
Space & 6::
Space & 7::
Space & 8::
Space & 9::
Space & 0::
Space & F2::
Space & F3::
Space & F5::
{
    SendCtrl(HotkeySuffix(ThisHotkey))
}

; CapsLock + wheel: Ctrl+wheel
CapsLock & WheelUp::
CapsLock & WheelDown::
{
    Send "{Blind}{LCtrl DownR}"
    Click HotkeySuffix(ThisHotkey)
    SetKeyDelay -1
    Send "{Blind}{LCtrl up}"
}

; CapsLock + LButton: Ctrl+click. Send, not SendInput: SendInput lost clicks.
CapsLock & LButton::Send "{LCtrl Down}{LButton}{LCtrl Up}"

; Modifier tracking. Flags rather than GetKeyState, which did not see keys
; coming through Synergy from the Mac. The LCtrl and LWin hotkeys set flags
; nothing read; they are kept, empty, so these keys are handled as before.
*~LCtrl::return
*~LCtrl Up::return
*~LAlt::state.altHold := true
*~LAlt Up::state.altHold := false
*~Shift::state.shiftHold := true
*~Shift Up::state.shiftHold := false
~LWin::SendInput "{Blind}{vk07}"  ; masks the release, so no Start menu
*LWin::return
*LWin Up::return

; CapsLock. Outside the game it is Ctrl, the same as CapsLock::Ctrl: these two
; hotkeys are exempt from Suspend, so they stay on while the rest are
; suspended. In the game the first press makes the RButton combinations.
; CapsLock & RButton has to be made before Space & RButton: the other way
; round, Space+CapsLock and Space+LCtrl locked up. (WatchGameWindow keeps caps
; lock off.)
#SuspendExempt
*CapsLock:: {
    if !state.gameActive {
        SetKeyDelay -1
        Send "{Blind}{Ctrl DownR}"
        state.capsCtrl := true
    } else if !state.keysInitialized {
        Hotkey "CapsLock & RButton", CapsRButton, "On"
        Hotkey "Space & RButton", SpaceRButton, "On"
        state.keysInitialized := true
    }
}
*CapsLock Up:: {
    if state.capsCtrl {  ; also when the game became active while CapsLock was held
        SetKeyDelay -1
        Send "{Blind}{Ctrl up}"
        state.capsCtrl := false
    }
}
#SuspendExempt False

; Remapped to themselves so that each press counts as a hotkey: Space reads
; A_TimeSincePriorHotkey to go at once to a group just selected.
1::1
2::2
3::3
4::4
5::5
6::6
7::7
8::8
9::9
0::0
F1::F1
F2::F2
F3::F3
F4::F4
F5::F5

; Space goes to the selection on release (a tap shorter than tapMs with no other
; key in between), so that holding it for patrol or stances sends nothing.
; Right after a group key, Tab or F1-F5 it is sent at once instead.
*Space:: {
    state.spaceCount++
    state.spaceHold := true
    if state.capsSpaceHold  ; CapsLock & Space Up was missed
        CapsSpaceRelease()
    state.spaceSentEarly := state.spaceCount = 1 && SincePriorHotkey() <= tapMs
        && InStr("|1|2|3|4|5|6|7|8|9|0|Tab|F1|F2|F3|F4|F5|", "|" A_PriorKey "|", true)
    if state.spaceSentEarly
        SendInput "{Space}"
}

*Space up:: {
    state.spaceHold := false
    if (!state.spaceSentEarly && state.spaceCount = 1 && SincePriorHotkey() <= tapMs && A_PriorKey == "Space")
        SendInput "{Space}"
    state.spaceSentEarly := false
    state.spaceCount := 0
}

; Space + LButton: Ctrl+Shift+click on the unit panel, else a double click if
; the mouse stayed put
Space & LButton:: {
    MouseGetPos &x, &y
    state.clickX := x, state.clickY := y
}

Space & LButton Up:: {
    if state.mousePressed  ; LButton was already down when Space came
        return
    MouseGetPos &releaseX, &releaseY
    clickX := state.clickX, clickY := state.clickY
    if (panelLeft < clickX && clickX < panelRight && panelTop < clickY && clickY < panelBottom)
        Send "{LCtrl Down}{Shift Down}{LButton}{Shift Up}{LCtrl Up}"
    else if (Abs(releaseX - clickX) < clickMargin && Abs(releaseY - clickY) < clickMargin) {
        if state.shiftHold
            SendInput "{Shift Down}{LButton}{LButton}{Shift Up}"
        else
            SendInput "{LButton}{LButton}"
    }
}

~LButton::state.mousePressed := true
~LButton Up::state.mousePressed := false

; LWin + mouse button: follow
LWin & RButton::CommandClick("e")
LWin & LButton::CommandClick("e")

; Made by the first CapsLock press (see *CapsLock)
CapsRButton(hotkeyName) {   ; CapsLock & RButton: attack move
    CommandClick("r", state.shiftHold)
}

SpaceRButton(hotkeyName) {  ; Space & RButton: patrol, attack move while CapsLock+Space is held
    CommandClick(state.capsSpaceHold ? "r" : "q", state.shiftHold)
}

; Stances and formations
; Where LWin is the second key, its release is masked with vk07, as by ~LWin:
; v2 does not do it by itself as v1 did, and the Search menu opened.
Space & LCtrl::SendOnce("spaceCtrlHold", defaultStance "z")
Space & LCtrl Up::state.spaceCtrlHold := false

Space & LWin:: {
    SendOnce("spaceWinHold", "zd")
    SendInput "{Blind}{vk07}"
}
Space & LWin Up::state.spaceWinHold := false

LWin & Space::SendOnce("winSpaceHold", "zd")
LWin & Space Up::state.winSpaceHold := false

CapsLock & Space:: {
    SendOnce("capsSpaceHold", "d")
    Hotkey "Space & RButton", SpaceRButton, "Off"  ; CapsLock & RButton takes over
}
CapsLock & Space Up::CapsSpaceRelease()

CapsLock & LAlt::SendOnce("capsAltHold", defaultStance "z")
CapsLock & LAlt Up::state.capsAltHold := false

CapsLock & LWin:: {
    SendOnce("capsWinHold", "c")
    SendInput "{Blind}{vk07}"
}
CapsLock & LWin Up::state.capsWinHold := false

Space & CapsLock::SendOnce("spaceCapsHold", defaultStance)
Space & CapsLock Up::state.spaceCapsHold := false

Space & LAlt::SendInput defaultStance "z"
Space & LAlt Up::return

LAlt & Space::return
LAlt & Space Up::Send "ca"

LAlt & Tab::AltTab


; ---- Game window ------------------------------------------------------------
; Outside the game all hotkeys but CapsLock's are suspended. In the game caps
; lock is kept off: on, it locked the keys.
WatchGameWindow() {
    if (!WinActive("ahk_group AoE2") = !state.gameActive)
        return
    state.gameActive := !state.gameActive
    if state.gameActive {
        ResetState()
        SetCapsLockState "AlwaysOff"
        Suspend false
    } else {
        Suspend true
        ReleaseCombo()  ; modifiers still held down by Space/CapsLock+Shift+key
        SetCapsLockState "Off"
    }
}


; ---- Debugging --------------------------------------------------------------
UpdateDebugTooltip() {
    ToolTip "prior key: " A_PriorKey "`nhotkey: " A_ThisHotkey "`nprior hotkey: " A_PriorHotkey
        . "`nspaceHold " state.spaceHold "  capsSpaceHold " state.capsSpaceHold "  spaceCapsHold " state.spaceCapsHold
        . "`nkeysInitialized " state.keysInitialized
}

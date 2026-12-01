; =============================================================================
;  AoE2 DE hotkeys - AutoHotkey v1.1
;
;  Cleaned version of hotkeys-input\mods14\2aoe-mac-standard-alt_switch-required147.ahk
;  and the five files it included, now in one file. It sends the same keys, and
;  its hotkeys are the same as before, with the same ~ and * prefixes.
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

#NoEnv
#SingleInstance Force
SetBatchLines -1
ListLines Off

; ---- Settings ---------------------------------------------------------------
; The game window. More windows can be added with further GroupAdd lines.
GroupAdd, AoE2, ahk_exe AoE2DE_s.exe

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
altHold := false         ; LAlt is down
shiftHold := false       ; a Shift is down
spaceHold := false       ; Space is down
spaceCount := 0          ; Space key-downs (auto-repeats too) since Space went down
spaceSentEarly := false  ; Space was already sent on press, after a group key
comboRelease := ""       ; keys that release the modifiers a Shift combo keeps down
keysInitialized := false ; CapsLock was pressed once and the RButton hotkeys exist
mousePressed := false    ; LButton is down by itself
; once per hold: set when a combination fires, cleared by its Up hotkey
tabHold := tabSpaceHold := spaceTabHold := tildeSpaceHold := spaceTildeHold := false
spaceCtrlHold := spaceWinHold := winSpaceHold := false
capsSpaceHold := capsAltHold := capsWinHold := spaceCapsHold := false
gameActive := false      ; the game window was active at the last check
capsCtrl := false        ; CapsLock went down outside the game and holds Ctrl down

Suspend, On  ; until WatchGameWindow sees the game
SetTimer, WatchGameWindow, 100
if showDebugTooltip
    SetTimer, ShowDebugTooltip, 50
return  ; end of the auto-execute section


; ---- Functions --------------------------------------------------------------

; The key after "&" in the running hotkey: "Space & F2" -> "F2", "` & 1" -> "1".
HotkeySuffix() {
    return SubStr(A_ThisHotkey, InStr(A_ThisHotkey, "&") + 2)
}

; Sends modifiers + key, e.g. ("LCtrl LAlt", "1") is Ctrl+Alt+1. While Shift is
; held, RShift is added and all the modifiers stay down until ReleaseCombo(),
; which the key's Up hotkey calls.
PressCombo(mods, key) {
    global shiftHold, comboRelease
    down := "", up := ""
    Loop, Parse, mods, %A_Space%
        down .= "{" A_LoopField " down}", up := "{" A_LoopField " up}" up
    if shiftHold {
        SendInput %down%{RShift down}{%key%}
        comboRelease := "{RShift up}" up
    } else
        SendInput %down%{%key%}%up%
}

ReleaseCombo() {
    global comboRelease
    if (comboRelease != "") {
        SendInput %comboRelease%
        comboRelease := ""
    }
}

; Ctrl+key. A Shift held down is lifted while it is sent.
SendCtrl(key) {
    SendInput {LCtrl down}{%key%}{LCtrl up}
}

; Sends keys once per hold of a combination: flag is set here, and the
; combination's Up hotkey clears it.
SendOnce(ByRef flag, keys) {
    if !flag {
        SendInput %keys%
        flag := true
    }
}

; A unit command key and a left click at the cursor. With Shift: the key twice
; (one was sometimes lost) and a Shift+click, which adds a waypoint. Uses Send,
; not SendInput, for its timing.
CommandClick(key, shift := false) {
    if shift
        Send %key%%key%{LShift down}{LButton}{LShift up}
    else
        Send %key%{LButton}
}

; End of CapsLock+Space: Space+RButton patrols again.
CapsSpaceRelease() {
    global capsSpaceHold
    capsSpaceHold := false
    Hotkey, Space & RButton, SpaceRButton, On
}

; Forgets the keys noted as held: when they were let go outside the game, their
; Up hotkeys did not run, as the hotkeys were suspended.
ResetState() {
    global
    if capsSpaceHold
        CapsSpaceRelease()  ; Space+RButton patrols again
    altHold := shiftHold := spaceHold := mousePressed := spaceSentEarly := false
    spaceCount := 0
    tabHold := tabSpaceHold := spaceTabHold := tildeSpaceHold := spaceTildeHold := false
    spaceCtrlHold := spaceWinHold := winSpaceHold := false
    capsAltHold := capsWinHold := spaceCapsHold := false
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
    PressCombo("LCtrl", HotkeySuffix())
return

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
    ReleaseCombo()
return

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
    PressCombo("LCtrl LAlt", HotkeySuffix())
return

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
    ReleaseCombo()
return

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
    SendCtrl(HotkeySuffix())
return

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
return

!F4::return  ; Alt+F4 does nothing

; Tab: Tab once per hold, a double tap Ctrl+Tab
Tab::
    if (A_PriorHotkey == "Tab Up" && A_TimeSincePriorHotkey <= tapMs)
        SendInput {LCtrl down}{Tab}{LCtrl up}
    else
        SendOnce(tabHold, "{Tab}")
    if GetKeyState("CapsLock", "T")  ; caps lock got turned on: it locks the keys
        SetCapsLockState, AlwaysOff
return
Tab Up::tabHold := false

~Tab & Space::SendOnce(tabSpaceHold, "{LCtrl down}{Tab}{LCtrl up}")
~Tab & Space Up::tabSpaceHold := false
~Space & Tab::SendOnce(spaceTabHold, "{LCtrl down}{Tab}{LCtrl up}")
~Space & Tab Up::spaceTabHold := false

; `: sent on release, unless Space is down; with Space: Ctrl+`
`::return
` Up::
    if !spaceHold
        SendInput {SC029}
return
` & Space::SendOnce(tildeSpaceHold, "{LCtrl down}{SC029}{LCtrl up}")
` & Space Up::tildeSpaceHold := false
Space & `::SendOnce(spaceTildeHold, "{LCtrl down}{SC029}{LCtrl up}")
Space & ` Up::spaceTildeHold := false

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
    if altHold
        SendInput % "{LCtrl down}{LAlt down}{" HotkeySuffix() "}{LAlt up}{LCtrl up}"
    else
        SendInput % "{LAlt down}{" HotkeySuffix() "}{LAlt up}"
return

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
    SendCtrl(HotkeySuffix())
return

; CapsLock + wheel: Ctrl+wheel
CapsLock & WheelUp::
CapsLock & WheelDown::
    Send {Blind}{LCtrl DownR}
    Click, % HotkeySuffix()
    SetKeyDelay -1
    Send {Blind}{LCtrl up}
return

; CapsLock + LButton: Ctrl+click. Send, not SendInput: SendInput lost clicks.
CapsLock & LButton::Send {LCtrl Down}{LButton}{LCtrl Up}

; Modifier tracking. Flags rather than GetKeyState, which did not see keys
; coming through Synergy from the Mac. The LCtrl and LWin hotkeys set flags
; nothing read; they are kept, empty, so these keys are handled as before.
*~LCtrl::return
*~LCtrl Up::return
*~LAlt::altHold := true
*~LAlt Up::altHold := false
*~Shift::shiftHold := true
*~Shift Up::shiftHold := false
~LWin::SendInput {Blind}{vk07}  ; masks the release, so no Start menu
*LWin::return
*LWin Up::return

; CapsLock. Outside the game it is Ctrl, the same as CapsLock::Ctrl: these two
; hotkeys start with Suspend Permit, so they stay on while the rest are
; suspended. In the game the first press makes the RButton combinations.
; CapsLock & RButton has to be made before Space & RButton: the other way
; round, Space+CapsLock and Space+LCtrl locked up. (WatchGameWindow keeps caps
; lock off.)
*CapsLock::
    Suspend, Permit
    if !gameActive {
        SetKeyDelay -1
        Send {Blind}{Ctrl DownR}
        capsCtrl := true
    } else if !keysInitialized {
        Hotkey, CapsLock & RButton, CapsRButton, On
        Hotkey, Space & RButton, SpaceRButton, On
        keysInitialized := true
    }
return
*CapsLock Up::
    Suspend, Permit
    if capsCtrl {  ; also when the game became active while CapsLock was held
        SetKeyDelay -1
        Send {Blind}{Ctrl up}
        capsCtrl := false
    }
return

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
*Space::
    spaceCount++
    spaceHold := true
    if capsSpaceHold  ; CapsLock & Space Up was missed
        CapsSpaceRelease()
    spaceSentEarly := spaceCount = 1 && A_TimeSincePriorHotkey <= tapMs
        && InStr("|1|2|3|4|5|6|7|8|9|0|Tab|F1|F2|F3|F4|F5|", "|" A_PriorKey "|", true)
    if spaceSentEarly
        SendInput {Space}
return

*Space up::
    spaceHold := false
    if (!spaceSentEarly && spaceCount = 1 && A_TimeSincePriorHotkey <= tapMs && A_PriorKey == "Space")
        SendInput {Space}
    spaceSentEarly := false
    spaceCount := 0
return

; Space + LButton: Ctrl+Shift+click on the unit panel, else a double click if
; the mouse stayed put
Space & LButton::MouseGetPos, clickX, clickY

Space & LButton Up::
    if mousePressed  ; LButton was already down when Space came
        return
    MouseGetPos, releaseX, releaseY
    if (panelLeft < clickX && clickX < panelRight && panelTop < clickY && clickY < panelBottom)
        Send {LCtrl Down}{Shift Down}{LButton}{Shift Up}{LCtrl Up}
    else if (Abs(releaseX - clickX) < clickMargin && Abs(releaseY - clickY) < clickMargin) {
        if shiftHold
            SendInput {Shift Down}{LButton}{LButton}{Shift Up}
        else
            SendInput {LButton}{LButton}
    }
return

~LButton::mousePressed := true
~LButton Up::mousePressed := false

; LWin + mouse button: follow
LWin & RButton::CommandClick("e")
LWin & LButton::CommandClick("e")

; Made by the first CapsLock press (see *CapsLock)
CapsRButton:   ; CapsLock & RButton: attack move
    CommandClick("r", shiftHold)
return

SpaceRButton:  ; Space & RButton: patrol, attack move while CapsLock+Space is held
    CommandClick(capsSpaceHold ? "r" : "q", shiftHold)
return

; Stances and formations
Space & LCtrl::SendOnce(spaceCtrlHold, defaultStance "z")
Space & LCtrl Up::spaceCtrlHold := false

Space & LWin::SendOnce(spaceWinHold, "zd")
Space & LWin Up::spaceWinHold := false

LWin & Space::SendOnce(winSpaceHold, "zd")
LWin & Space Up::winSpaceHold := false

CapsLock & Space::
    SendOnce(capsSpaceHold, "d")
    Hotkey, Space & RButton, SpaceRButton, Off  ; CapsLock & RButton takes over
return
CapsLock & Space Up::CapsSpaceRelease()

CapsLock & LAlt::SendOnce(capsAltHold, defaultStance "z")
CapsLock & LAlt Up::capsAltHold := false

CapsLock & LWin::SendOnce(capsWinHold, "c")
CapsLock & LWin Up::capsWinHold := false

Space & CapsLock::SendOnce(spaceCapsHold, defaultStance)
Space & CapsLock Up::spaceCapsHold := false

Space & LAlt::SendInput % defaultStance "z"
Space & LAlt Up::return

LAlt & Space::return
LAlt & Space Up::Send ca

LAlt & Tab::AltTab


; ---- Game window ------------------------------------------------------------
; Outside the game all hotkeys but CapsLock's are suspended. In the game caps
; lock is kept off: on, it locked the keys.
WatchGameWindow:
    if (!WinActive("ahk_group AoE2") = !gameActive)
        return
    gameActive := !gameActive
    if gameActive {
        ResetState()
        SetCapsLockState, AlwaysOff
        Suspend, Off
    } else {
        Suspend, On
        ReleaseCombo()  ; modifiers still held down by Space/CapsLock+Shift+key
        SetCapsLockState, Off
    }
return


; ---- Debugging --------------------------------------------------------------
ShowDebugTooltip:
    ToolTip, % "prior key: " A_PriorKey "`nhotkey: " A_ThisHotkey "`nprior hotkey: " A_PriorHotkey
        . "`nspaceHold " spaceHold "  capsSpaceHold " capsSpaceHold "  spaceCapsHold " spaceCapsHold
        . "`nkeysInitialized " keysInitialized
return

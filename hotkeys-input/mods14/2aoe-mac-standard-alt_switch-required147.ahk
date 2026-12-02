;Warn  ; Enable warnings to assist with detecting common errors.
;#SendMode Input  ; Recommended for new scripts due to its superior speed and reliability.
SetWorkingDir %A_ScriptDir%  ; Ensures a consistent starting directory.

;SetKeyDelay , -1
;SetKeyDelay , 10
;SetMouseDelay , -1
#NoEnv  ; Recommended for performance and compatibility with future AutoHotkey releases.
;#UseHook
;#MaxHotkeysPerInterval, 200
#Include mouse_selecting.ahk ; globals, margins and interface
;---------------------;
;variables
; for numbers andl etters
altHold := false ; using alt
shiftHold := false ; support for holding shift
spaceHold := false ; used for resetting
winHold := false
;capsHold := false

tabHold := false
; to avoid multiple clicks in letters in space other
tabSpaceHold := false
spaceTabHold := false
tildeSpaceHold := false
spaceTildeHold := false

;for space letters
wasShiftPressed :=false 
wasSpacePressed := false

; for space focus
spacekeys := ["1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "Tab", "F1", "F2", "F3", "F4", "F5"]
wasNumber := false
counterSpace :=0 

; for stances
defaultAction := true ; the default actions is just patrol/Attack move, without stand ground stance
defensiveStance := false ; if false set to aggresive

keysInitialized := false
spaceOn := false

capsSpaceHold := False
spaceCapsHold := False

capsAltHold := false

capsWinHold := false


;#include debug3.ahk
;#include debug.ahk
#Include space_caps_letters.ahk
#Include space_other.ahk
#Include caps_lbutton.ahk
;---------------------;
;+0
; general basic key bindings
; keyboard events variables controllers for mac synergy but avoids locking
  *~LCtrl:: ctrlHold := true 
  *~LCtrl Up:: ctrlHold := false 

*~LAlt:: altHold := true ; used for stances/patrol 
*~LAlt Up:: altHold := false 

 ; double shift default stance mode switch
*~Shift:: shiftHold := true 
*~Shift Up:: shiftHold := false ;used for stances/patrol 

;blocks win also
~LWin::SendInput {Blind}{vk07}
*LWin:: winHold := true ; used for stances/patrol 
*LWin Up:: winHold := false 

;SetCapsLockState, alwaysoff
*CapsLock::
 	 	if not keysInitialized {
		 SetCapsLockState, alwaysoff
		 ; caps needs to be set before space, because space+caps/ctrl is locking when used as a normaly key-bindings
		Hotkey, CapsLock & RButton, capsButton, on
		Hotkey, Space & RButton, spaceButton, on
		spaceOn := True
		keysInitialized := True
	}
 ;capsHold := True
 return
*CapsLock Up:: 
return
;capsHold := False

; for A_TimeSincePriorHotkey space focus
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

;---------------------; basic space
; +1 
; space work as focus on Up, due to not sending focus when doing patrol/stances, but there are exceptions for numbers, f-keys and tab 
*Space::
	counterSpace++
	spaceHold := true
	; avoid locks
	
	; when stucked capsSpace Up missing
	if capsSpaceHold 
		GoSub CapsLock & Space Up
	; check if do focus already, usually done on Space Up to not interfere with other combinations
	Loop % spacekeys.Length()
		if (A_PriorKey == spacekeys[A_Index])
			{
				wasNumber := true
				break
			}
	; it sometimes send keys when it should not for example tc-units switching may start unatteneded unit production
	;doubleSpace(wasPrior, counterDoubleSpace) 
	if  (wasNumber and counterSpace == 1 and A_TimeSincePriorHotkey <= 200)	
		SendInput {Space}
	else
		wasNumber := false
return

*Space up::
	spaceHold := false
	; and not wasPrior 
	;  prior key blocks space+caps for running space afterwards
	if (not wasNumber and counterSpace ==1 and  A_TimeSincePriorHotkey <= 200 and A_PriorKey =="Space") 
	{
		SendInput {Space}
	}
	; obsolete - it was need becauwse caps+space stucks sometimes, but at least it is a good indicator, as then it will do attack move instead of patrol
	
	; needed to be add because when caps+space caps is up and then space+ctrl patrol may be erased 
	; if done on press messes the space+rbutton shortcut to work as an attackmove (not sure)
	; if not spaceOn  ; sometimes it needs to be overrided directly because space stars working as attackmove
	 ; {
		; Hotkey, Space & RButton, spaceButton, on
	    ; spaceOn:=True 
	  ; }
	;wasPrior := False
	wasNumber := False		
	counterSpace := 0
	;spaceCapsHold:= False ; was used for blocking reverse, dont know if needed


return  

;---------------------; space/ctrl + LButton functions
;+4
;---------------------;  space + LButton bindings

mousePressed :=False

; checks if not isInRectangle (interface), isWithinMargin ( selection) to do a double click+ space
; space+lbuttSon+(shift)
Space & LButton:: MouseGetPos, xpos1, ypos1 

; 1; box unit interface(coordinates)+2; mouse didn't move (double click)/selection
Space & LButton Up::
	; to solve lock when mouse is pressed and i do space
	if mousePressed 
		return
	MouseGetPos xpos2, ypos2
	if isInRectangle(xpos1,ypos1)
	{
		;SetKeyDelay -1   ; If the destination key is a mouse button, SetMouseDelay is used instead.
		;SetMouseDelay -1   ; If the destination key is a mouse button, SetMouseDelay is used instead.
		Send {LCtrl Down}{Shift Down}{LButton}{Shift Up}{LCtrl Up}
	}
	else if (isWithinMargin(xpos1,ypos1, xpos2, ypos2)) ; mouse didn't move, so do second click
	{

		;SetKeyDelay -1   ; If the destination key is a mouse button, SetMouseDelay is used instead.
		;SetMouseDelay -1   ; If the destination key is a mouse button, SetMouseDelay is used instead.
		if shiftHold 
			SendInput {Shift Down}{LButton}{LButton}{Shift Up}
		else 
			SendInput  {LButton}{LButton}
	}
return

~LButton:: mousePressed:= True
 ~LButton Up:: mousePressed := False

;---------------------  space/caps + rbutton
;+5 
;
#Include patrol_stances_functions.ahk

LWin & RButton::followSend()
LWin & LButton::followSend()
;---------------------  space+ rbutton
spaceCtrlHold := False
ctrlSpaceHold := False

spaceWinHold := False
winSpaceHold := False

 capsButton:
	;if not spaceCapsHold 
	attackMoveSend(shiftHold)
	; also needs to be send because it not always triggers
 return
 
 ; space is leaked when SendInput
 spaceButton:
 	  ;change for to one way to patrol other attack move
	  ;if spaceCapsHold or capsSpaceHold
	  if  capsSpaceHold
		attackMoveSend(shiftHold)
	  else
		  patrolSend(shiftHold)

 return
		
; resets to aggresive and line, may click patrol, because space first
Space & LCtrl:: 
holdTriggerAttackPatrol(spaceCtrlHold, defensiveStance )
;Hotkey, Space & RButton,  spaceButton,on
return
Space & LCtrl Up:: spaceCtrlHold :=False

; this evalues market ERROR (ctrl + z) instead of just a
;LCtrl & Space::  holdTriggerAttackPatrol(ctrlSpaceHold, defensiveStance)
;LCtrl & Space Up:: ctrlSpaceHold :=False

; doReset sets stand ground and aggresive
Space & LWin::   holdTriggerAttackPatrol(spaceWinHold, defensiveStance, doReset :=False)
Space & LWin Up:: spaceWinHold :=False

; doReset sets stand ground and aggresive
LWin & Space::   holdTriggerAttackPatrol(winSpaceHold, defensiveStance, doReset :=False)
LWin & Space Up::  winSpaceHold := False





CapsLock & Space:: 
	;SetCapsLockState, alwaysoff
	
	holdTriggerAttackPatrol(capsSpaceHold, defensiveStance,  doReset := False, resetToLine:=False)
	 	 ; of needs to be added as option
	Hotkey, Space & RButton,  spaceButton, off
   spaceOn:=False
	return
CapsLock & Space Up:: 
	   capsSpaceHold:= False
	   Hotkey, Space & RButton,  spaceButton,on
	   spaceOn:=True
return

CapsLock & LAlt::  holdTriggerAttackPatrol(capsAltHold, defensiveStance)
CapsLock & LAlt Up::  capsAltHold := False

CapsLock & LWin::  doScatter(capsWinHold)
CapsLock & LWin Up::  capsWinHold := False

;Space & CapsLock:: spaceCapsHold := True
;Space & CapsLock:: holdTriggerAttackPatrol(spaceCapsHold, defensiveStance, doReset := False, resetToLine:=False )
; if other way - space->caps do reset, but without reset to line
Space & CapsLock:: holdTriggerAttackPatrol(spaceCapsHold, defensiveStance, doReset := True, resetToLine:=False )
Space & CapsLock Up:: spaceCapsHold:= False



;---------------------  space + alt
; removed tilde, not sure if needed
; default -  double space is not used currently
Space & LAlt::  
	stance :=getStance(defensiveStance)
	SendInput  {%stance%}z ; line, defensive-default state, 
	return
Space & LAlt Up:: return


; patrol spread when up
LAlt & Space::  return
LAlt & Space Up:: Send ca ; scatter, aggresive

LAlt & Tab::AltTab	
; fix for blocking keys after alt-tabing
;---------------------; space + keys modifiers
; +3
; space ctrl behaviour: f3,f5,Tab, Tilde(alt) 	

Space & F2:: SendInput {LCtrl down}{F2}{LCtrl up}

Space & F3:: SendInput {LCtrl down}{F3}{LCtrl up}
Space & F5:: SendInput {LCtrl down}{F5}{LCtrl up}

; disable alt-f4
!F4::Return	

;---------------------;
; function generator for tab and tilde
holdTrigger(ByRef holderFlag, ByRef key, byRef supportKey := false)
{
	if not holderFlag
 	 {	
		; changed from SendInput because caps-tab issue
		if supportKey
		  SendInput {%supportKey% Down}{%key%}{%supportKey% Up}	
		else 
		  SendInput {%key%}
		 
		holderFlag := true
	  }
}

ctrlTab:
SendInput {LCtrl down}{Tab}{LCtrl up}
return

;-------- Tab modifiers
Tab:: 
	; changed from SendInput because caps-tab issue
	if  (  A_PriorHotKey == "Tab Up" and A_TimeSincePriorHotkey <= 200)			
		SendInput {LCtrl down}{Tab}{LCtrl up}
	else										
	    holdTrigger(tabHold, "Tab")
	;fix for caps lock accidental on, send locks keyboard
	state := GetKeyState("CapsLock", "T") 
		if state
		 SetCapsLockState, alwaysoff
return		

Tab Up:: tabHold := false

~Tab & Space::  holdTrigger(tabSpaceHold, "Tab", "LCtrl")							
~Tab & Space Up::  tabSpaceHold := false

 ~Space &  Tab::   holdTrigger(spaceTabHold, "Tab", "LCtrl")
 ~Space &  Tab Up::  SpaceTabHold := false
		
;-------- Tilde modifiers
 `:: return
` Up:: 
	if not spaceHold		
		SendInput {SC029}		
	return
	
` & Space:: holdTrigger(tildeSpaceHold, "SC029", "LCtrl")
` & Space Up::  tildeSpaceHold := False

Space & `::   holdTrigger(spaceTildeHold, "SC029", "LCtrl")
Space & ` Up::  spaceTildeHold := False
;Space & vkC0sc029:: Send {LCtrl down}{SC029}{LCtrl up}


simpleCtrl(ByRef groupNumber)
{
	SendInput {LCtrl down}{%groupNumber%}{LCtrl up}
}

; function generator for tilde(ctrl) alt + number
altholder(ByRef groupNumber, ByRef althold)
{
	if althold
		 SendInput {LCtrl Down}{LAlt Down}{%groupNumber%}{LAlt Up}{LCtrl Up}
	else
		simpleCtrl(groupNumber)

}

simpleAlt(ByRef groupNumber)
{
	SendInput {LAlt down}{%groupNumber%}{LAlt up}
}

; function generator for tilde(ctrl) alt + number
altholder2(ByRef groupNumber, ByRef altHold)
{
	if altHold
		 SendInput {LCtrl Down}{LAlt Down}{%groupNumber%}{LAlt Up}{LCtrl Up}
	else
		simpleAlt(groupNumber)

}


; tilde works as ctrl
;` & 1:: altholder(1, altHold)
;1 & `:: altholder(1, altHold) - confusing with worker
;` & 2:: altholder(2, altHold)
;` & 3:: altholder(3, altHold)
;` & 4:: altholder(4, altHold)
;` & 5:: altholder(5, altHold)
;` & 6:: altholder(6, altHold)
;` & 7:: altholder(7, altHold)
;` & 8:: altholder(8, altHold)
;` & 9:: altholder(9, altHold)
;` & 0:: altholder(0, altHold)


; tilde works as ctrl
` & 1:: altholder2(1, altHold)
` & 2:: altholder2(2, altHold)
` & 3:: altholder2(3, altHold)
` & 4:: altholder2(4, altHold)
` & 5:: altholder2(5, altHold)
` & 6:: altholder2(6, altHold)
` & 7:: altholder2(7, altHold)
` & 8:: altholder2(8, altHold)
` & 9:: altholder2(9, altHold)
` & 0:: altholder2(0, altHold)



Space & 1:: simpleCtrl(1)
Space & 2:: simpleCtrl(2)
Space & 3:: simpleCtrl(3)
Space & 4:: simpleCtrl(4)
Space & 5:: simpleCtrl(5)
Space & 6:: simpleCtrl(6)
Space & 7:: simpleCtrl(7)
Space & 8:: simpleCtrl(8)
Space & 9:: simpleCtrl(9)
Space & 0:: simpleCtrl(0)


;Space & 1:: simpleAlt(1)
;Space & 2:: simpleAlt(2)
;Space & 3:: simpleAlt(3)
;Space & 4:: simpleAlt(4)
;Space & 5:: simpleAlt(5)
;Space & 6:: simpleAlt(6)
;Space & 7:: simpleAlt(7)
;Space & 8:: simpleAlt(8)
;Space & 9:: simpleAlt(9)
;Space & 0:: simpleAlt(0)
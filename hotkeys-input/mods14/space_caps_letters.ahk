	;---------------------; space + letters modifiers
; +2
; space as ctrl behaviour with letters
keyGenerator(keyName) 
{
	global wasShiftPressed
	global shiftHold
	;global altHold
	;MsgBox %keyName%
	If shiftHold {
		SendInput {LCtrl down}{RShift down}{%keyName%}
		wasShiftPressed := True
	}
	Else
		SendInput {LCtrl down}{%keyName%}{LCtrl up}
}


keyGeneratorUp() 
{
	global wasShiftPressed
	If wasShiftPressed {
		SendInput {RShift up}{LCtrl up}
		wasShiftPressed := False
	}
}

keyGeneratorAlt(keyName) 
{
	global wasShiftPressed
	global shiftHold
	;global altHold
	;MsgBox %keyName%
	If shiftHold {
		SendInput {LAlt down}{RShift down}{%keyName%}
		wasShiftPressed := True
	}
	Else
		SendInput {LAlt down}{%keyName%}{LAlt up}
}

keyGeneratorAltUp() 
{
	global wasShiftPressed
	If wasShiftPressed {
		SendInput {RShift up}{LAlt up}
		wasShiftPressed := False
	}
}

keyGeneratorCtrlAlt(keyName) 
{
	global wasShiftPressed
	global shiftHold
	;global altHold
	;MsgBox %keyName%
	If shiftHold {
		SendInput {LCtrl down}{LAlt down}{RShift down}{%keyName%}
		wasShiftPressed := True
	}
	Else
		SendInput {LCtrl down}{LAlt down}{%keyName%}{LAlt up}{LCtrl up}
}

keyGeneratorCtrlAltUp() 
{
	global wasShiftPressed
	If wasShiftPressed {
		SendInput {RShift up}{LAlt up}{LCtrl up}
		wasShiftPressed := False
	}
}


keyGeneratorShiftVersion(keyName) 
{
	global wasShiftPressed
	global shiftHold
	;global altHold
	;MsgBox %keyName%
	If shiftHold {
		SendInput {LCtrl down}{%keyName%}{LCtrl up}
		wasShiftPressed := True
	}
	Else
		SendInput {LCtrl down}{%keyName%}{LCtrl up}
}

keyGeneratorShiftVersionUp() 
{
	global wasShiftPressed
	If wasShiftPressed {
		wasShiftPressed := False
	}
}



Space & q:: keyGenerator("q")
Space & q Up::  keyGeneratorUp()
Space & w:: keyGenerator("w") 
Space & w Up::  keyGeneratorUp()
Space & e:: keyGenerator("e")
Space & e Up::  keyGeneratorUp()
Space & r:: keyGenerator("r")
Space & r Up::  keyGeneratorUp()
Space & t:: keyGenerator("t")
Space & t Up::  keyGeneratorUp()


Space & a:: keyGenerator("a")
Space & a Up::  keyGeneratorUp()
Space & s:: keyGenerator("s")
Space & s Up::  keyGeneratorUp()
Space & d:: keyGenerator("d")
Space & d Up::  keyGeneratorUp()
Space & f:: keyGenerator("f")
Space & f Up::  keyGeneratorUp()
Space & g:: keyGenerator("g")
Space & g Up::  keyGeneratorUp()

Space & h:: keyGenerator("h")
Space & h Up::  keyGeneratorUp()

Space & z:: keyGenerator("z")
Space & z Up::  keyGeneratorUp()
Space & x:: keyGenerator("x")
Space & x Up::  keyGeneratorUp()
Space & c:: keyGeneratorShiftVersion("c")
Space & c Up::  keyGeneratorShiftVersionUp()
Space & v:: keyGeneratorShiftVersion("v")
Space & v Up::  keyGeneratorShiftVersionUp()
Space & b:: keyGeneratorShiftVersion("b")
Space & b Up::  keyGeneratorShiftVersionUp()
;---------------------; caps lock + numbers

;keyGeneratorAlt
;keyGeneratorAltUp

CapsLock & 1:: keyGeneratorCtrlAlt("1")
CapsLock & 1 Up::  keyGeneratorCtrlAltUp()
CapsLock & 2:: keyGeneratorCtrlAlt("2")
CapsLock & 2 Up::  keyGeneratorCtrlAltUp()
CapsLock & 3:: keyGeneratorCtrlAlt("3")
CapsLock & 3 Up::  keyGeneratorCtrlAltUp()
CapsLock & 4:: keyGeneratorCtrlAlt("4")
CapsLock & 4 Up::  keyGeneratorCtrlAltUp()
CapsLock & 5:: keyGeneratorCtrlAlt("5")
CapsLock & 5 Up::  keyGeneratorCtrlAltUp()
CapsLock & 6:: keyGeneratorCtrlAlt("6")	
CapsLock & 6 Up::  keyGeneratorCtrlAltUp()
CapsLock & 7:: keyGeneratorCtrlAlt("7")
CapsLock & 7 Up::  keyGeneratorCtrlAltUp()
CapsLock & 8:: keyGeneratorCtrlAlt("8")
CapsLock & 8 Up::  keyGeneratorCtrlAltUp()
CapsLock & 9:: keyGeneratorCtrlAlt("9")
CapsLock & 9 Up::  keyGeneratorCtrlAltUp()
CapsLock & 0:: keyGeneratorCtrlAlt("0")
CapsLock & 0 Up::  keyGeneratorCtrlAltUp()



;---------------------; caps lock + keys modifiers
CapsLock & q:: keyGenerator("q")
CapsLock & q Up::  keyGeneratorUp()
CapsLock & w:: keyGenerator("w") 
CapsLock & w Up::  keyGeneratorUp()
CapsLock & e:: keyGenerator("e")
CapsLock & e Up::  keyGeneratorUp()
CapsLock & r:: keyGenerator("r")
CapsLock & r Up::  keyGeneratorUp()
CapsLock & t:: keyGenerator("t")
CapsLock & t Up::  keyGeneratorUp()


CapsLock & a:: keyGenerator("a")
CapsLock & a Up::  keyGeneratorUp()
CapsLock & s:: keyGenerator("s")
CapsLock & s Up::  keyGeneratorUp()
CapsLock & d:: keyGenerator("d")
CapsLock & d Up::  keyGeneratorUp()
CapsLock & f:: keyGenerator("f")
CapsLock & f Up::  keyGeneratorUp()
CapsLock & g:: keyGenerator("g")
CapsLock & g Up::  keyGeneratorUp()

CapsLock & h:: keyGenerator("h")
CapsLock & h Up::  keyGeneratorUp()

CapsLock & z:: keyGenerator("z")
CapsLock & z Up::  keyGeneratorUp()
CapsLock & x:: keyGenerator("x")
CapsLock & x Up::  keyGeneratorUp()
CapsLock & c:: keyGeneratorShiftVersion("c")
CapsLock & c Up::  keyGeneratorShiftVersionUp()
CapsLock & v:: keyGeneratorShiftVersion("v")
CapsLock & v Up::  keyGeneratorShiftVersionUp()
CapsLock & b:: keyGeneratorShiftVersion("b")
CapsLock & b Up::  keyGeneratorShiftVersionUp()

; this messes up the altgr-c 
Ctrl & c:: keyGeneratorShiftVersion("c")
Ctrl & c Up::  keyGeneratorShiftVersionUp()
Ctrl & v:: keyGeneratorShiftVersion("v")
Ctrl & v Up::  keyGeneratorShiftVersionUp()
Ctrl & b:: keyGeneratorShiftVersion("b")
Ctrl & b Up::  keyGeneratorShiftVersionUp()
;stances functions

;patrol/altPatrol function
patrolSend(ByRef shiftClick:= false) 
{
	if not shiftClick
		Send q{LButton} ; patrol
	Else
		Send qq{LShift Down}{LButton}{LShift Up} ; patrol
	; adddded second q due to timing issues
}
patrolSendInput(ByRef shiftClick:= false) 
{
	if not shiftClick
		SendInput q{LButton} ; patrol
	Else
		SendInput q{LShift Down}{LButton}{LShift Up} ; patrol
}

attackMoveSend(ByRef shiftClick:= false)
{

	if not shiftClick
		Send r{LButton} ; attackMove
	Else
		Send rr{LShift Down}{LButton}{LShift Up} ; attackMove checkpoints
; adddded second r due to timing issues
}	


attackMoveSendInput(ByRef shiftClick:= false)
{

	if not shiftClick
		SendInput r{LButton} ; attackMove
	Else
		SendInput r{LShift Down}{LButton}{LShift Up} ; attackMove checkpoints
}	

followSend()
{
		Send e{LButton} ; attackMove
}	

; set current global stance
getStance(ByRef doDefensiveStance) 
{ 
	if (doDefensiveStance)
		return "s"
	else  ; aggresive
		return "a"
}

setDefaultStance(doDefensive, resetToLine) {
		stance :=getStance(doDefensive)
		if resetToLine
			SendInput  {%stance%}z ; default state, line
		else 
			SendInput  {%stance%} ; default state, line
}

setLine(resetToLine) {		
		if not resetToLine
			SendInput  d ; stand ground
		Else
			SendInput  zd ; line and stand ground
}


holdTriggerAttackPatrol(ByRef holderFlag, ByRef doDefensive, ByRef doReset:= True, ByRef resetToLine :=True )
{
	if not holderFlag
 	 {	
		if doReset
		  setDefaultStance(doDefensive, resetToLine)
		else 
		   setLine(resetToLine) 
		holderFlag := true
	  }

}



setDefaultStanceSend(doDefensive, resetToLine) {
		stance :=getStance(doDefensive)
		if resetToLine
			Send  {%stance%}z ; default state, line
		else 
			Send  {%stance%} ; default state, line
}


setLineSend(resetToLine) {		
		if not resetToLine
			Send  d ; stand ground
		Else
			Send  zd ; line and stand ground
}

holdTriggerAttackPatrolSend(ByRef holderFlag, ByRef doDefensive, ByRef doReset:= True, ByRef resetToLine :=True )
{
	if not holderFlag
 	 {	
		if doReset
		  setDefaultStanceSend(doDefensive, resetToLine)
		else 
		   setLineSend(resetToLine) 
		holderFlag := true
	  }
}

doScatter(ByRef holderFlag)
{
	if not holderFlag
 	 {	
		SendInput c
		holderFlag := true
	  }
}






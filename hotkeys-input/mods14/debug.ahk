
global PriorKeys := []
ih := InputHook()
ih.KeyOpt("{All}", "NV")
ih.OnKeyDown := Func("priorKeyHandler")
 ih.BackspaceIsUndo := false
 ih.Start()

  priorKeyHandler(ih, vk, sc) {
	global PriorKeys

	  vk := Format("vk{:x}", vk)
	  sc := Format("sc{:x}", sc)++++++++++++++++++
	  name := GetKeyName(vk sc)

	 PriorKeys.InsertAt(1, {name: (name != "") ? name : "undefined", vk: vk, sc: sc})
  }


 SetTimer, Display2PriorKey, 50
 Display2PriorKey:
	  ToolTip, % "`nPrior Hotkey: " A_PriorHotkey "`nPrior Key: "  A_PriorKey
	  ;ToolTip, % PriorKeys[2].name "`nPrior Hotkey: " A_PriorHotkey "`nPrior Key: "  A_PriorKey
 return
using OWML.ModHelper;
using System.Collections;
using System;
using UnityEngine;

public interface INorwegianLocalization {
    void RegisterLanguage(ModBehaviour mod, string name, string path);
}
public class Norwegian : ModBehaviour {
    const string Label = "Norsk bokmål";
    void Start() {
        var api = ModHelper.Interaction.TryGetModApi<INorwegianLocalization>("xen.LocalizationUtility");
        api.RegisterLanguage(this, Label, "assets/Translation.xml");
    }
}

import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

ApplicationWindow {
    id: win
    required property url shaderUrl
    visible: true
    width: 1000
    height: 760
    minimumWidth: 820
    minimumHeight: 650
    title: "AyoUP | Qt Quick - laboratorium materiałów"
    color: "#171b20"
    property real pointerX: 0.4
    property real pointerY: 0.4
    readonly property var materials: [
        {name: "Aluminium", tint: "#aaaeb2", mode: 0},
        {name: "Ciemny tytan", tint: "#525963", mode: 0},
        {name: "Miedź", tint: "#aa7558", mode: 0},
        {name: "Szczotkowane złoto", tint: "#d9af49", mode: 0},
        {name: "Szczotkowane srebro", tint: "#d2d7de", mode: 0},
        {name: "Szmaragd", tint: "#078b4d", mode: 1},
        {name: "Diament", tint: "#e0e9f4", mode: 2},
        {name: "Rubin", tint: "#bc1246", mode: 1},
        {name: "Bursztyn", tint: "#cb8016", mode: 3},
        {name: "Sznury lniane", tint: "#d9ccb0", mode: 4},
        {name: "Matowe mrożone szkło", tint: "#b3cbd2", mode: 5},
        {name: "Przegrzana stal", tint: "#64717d", mode: 6},
        {name: "Karbon", tint: "#252a32", mode: 7},
        {name: "Stare drewno", tint: "#805b3b", mode: 8},
        {name: "Marmur", tint: "#d1ccc1", mode: 9},
        {name: "Granit", tint: "#9b938a", mode: 10},
        {name: "Bazalt", tint: "#33383b", mode: 11},
        {name: "Chropowaty tytan", tint: "#888e96", mode: 12},
        {name: "Andezyt", tint: "#777771", mode: 13},
        {name: "Ceglana pustynia", tint: "#b65b35", mode: 14},
        {name: "Wełna angora", tint: "#eee8da", mode: 15}
    ]
    property var selectedMaterial: materials[Math.max(0, material.currentIndex)]
    property color metal: selectedMaterial.tint
    property real materialMode: selectedMaterial.mode

    component MaterialSample: MaterialPanel {
        shaderUrl: win.shaderUrl
        materialColor: win.metal
        materialMode: win.materialMode
        grainStrength: grain.value
        chaos: disorder.value
        curvature: curve.value
        roughness: rough.value
        anisotropy: aniso.value
        lightX: follow.checked ? win.pointerX : lightXSlider.value
        lightY: follow.checked ? win.pointerY : lightYSlider.value
        lightPower: power.value
        HoverHandler {
            onPointChanged: {
                if (hovered) {
                    win.pointerX = Math.max(0, Math.min(1, point.position.x / parent.width))
                    win.pointerY = Math.max(0, Math.min(1, point.position.y / parent.height))
                }
            }
        }
    }
    component Param: ColumnLayout {
        id: param
        property string label
        property alias value: slider.value
        property alias from: slider.from
        property alias to: slider.to
        property alias enabledSlider: slider.enabled
        Layout.fillWidth: true
        spacing: 0
        RowLayout {
            Layout.fillWidth: true
            Label { text: param.label; color: "#e5e9ef"; Layout.fillWidth: true }
            Label { text: slider.value.toFixed(2); color: "#9fc8dd" }
        }
        Slider {
            id: slider
            Layout.fillWidth: true
            from: 0
            to: 1
            stepSize: 0.01
        }
    }

    RowLayout {
        anchors.fill: parent
        anchors.margins: 24
        spacing: 24
        ColumnLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 12
            Label { text: "AYO / MATERIAL LAB"; color: "#a5b6c4"; font.letterSpacing: 2 }
            Label { text: material.currentText; color: "#f0f3f6"; font.pixelSize: 26 }
            Label { text: "Shader proceduralny • bez tekstury PNG"; color: "#aab5bf" }
            Rectangle {
                Layout.fillWidth: true
                Layout.fillHeight: true
                color: "#22282f"
                radius: 16
                RowLayout {
                    anchors.fill: parent
                    anchors.margins: 22
                    spacing: 26
                    ColumnLayout {
                        Layout.fillHeight: true
                        Label { text: "60 px"; color: "#bfc9d3"; Layout.alignment: Qt.AlignHCenter }
                        MaterialSample {
                            Layout.preferredWidth: 60
                            Layout.fillHeight: true
                            Column {
                                anchors.fill: parent
                                anchors.topMargin: 15
                                anchors.bottomMargin: 15
                                Text { anchors.horizontalCenter: parent.horizontalCenter; text: "A"; color: "#233139"; font.pixelSize: 32; font.bold: true }
                            }
                            Column {
                                anchors.bottom: parent.bottom
                                anchors.bottomMargin: 15
                                anchors.horizontalCenter: parent.horizontalCenter
                                spacing: 18
                                Repeater {
                                    model: ["◎", "⚙", "⏻"]
                                    Text { anchors.horizontalCenter: parent.horizontalCenter; text: modelData; color: "#233139"; font.pixelSize: 27 }
                                }
                            }
                        }
                    }
                    ColumnLayout {
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        Label { text: "Powiększona próbka"; color: "#bfc9d3"; Layout.alignment: Qt.AlignHCenter }
                        MaterialSample { Layout.fillWidth: true; Layout.fillHeight: true }
                    }
                }
            }
            Label { text: "Obie próbki są renderowane w czasie rzeczywistym."; color: "#aab5bf"; wrapMode: Text.WordWrap; Layout.fillWidth: true }
        }
        Rectangle {
            Layout.preferredWidth: 320
            Layout.fillHeight: true
            radius: 16
            color: "#252c34"
            ScrollView {
                anchors.fill: parent
                anchors.margins: 18
                contentWidth: availableWidth
                clip: true
                ColumnLayout {
                    width: parent.width
                    spacing: 6
                    Label { text: "Parametry materiału"; color: "#f0f3f6"; font.pixelSize: 20 }
                    ComboBox {
                        id: material
                        Layout.fillWidth: true
                        model: win.materials
                        textRole: "name"
                    }
                    Param { id: grain; label: "Intensywność faktury"; to: 2; value: 1.0 }
                    Param { id: disorder; label: win.materialMode === 14 ? "Nieregularność / skala wydm" : "Chaos / skala faktury"; value: 0.65 }
                    Param { id: curve; label: win.materialMode === 14 ? "Wysokość wydm" : "Wypukłość"; value: 0.82 }
                    Param { id: rough; label: "Szorstkość refleksu"; value: 0.36 }
                    Param { id: aniso; label: "Anizotropia (metale)"; value: 0.75 }
                    Param { id: power; label: "Natężenie światła"; to: 1.5; value: 1.0 }
                    CheckBox { id: follow; text: "Światło podąża za kursorem"; palette.windowText: "#e5e9ef"; palette.text: "#e5e9ef" }
                    Param { id: lightXSlider; label: "Pozycja światła X"; value: 0.40; enabledSlider: !follow.checked }
                    Param { id: lightYSlider; label: "Pozycja światła Y"; value: 0.40; enabledSlider: !follow.checked }
                    Button {
                        Layout.fillWidth: true
                        text: "Przywróć ustawienia"
                        onClicked: {
                            material.currentIndex=0; grain.value=1; disorder.value=.65
                            curve.value=.82; rough.value=.36; aniso.value=.75
                            power.value=1; follow.checked=false
                            lightXSlider.value=.40; lightYSlider.value=.40
                        }
                    }
                }
            }
        }
    }
}

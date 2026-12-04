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
    property color metal: ["#aaaeb2", "#525963", "#aa7558", "#d9af49",
                           "#d2d7de", "#078b4d", "#e0e9f4", "#bc1246",
                           "#cb8016", "#b0a078", "#b3cbd2"][material.currentIndex]
    property real materialMode: [0,0,0,0,0,1,2,1,3,4,5][material.currentIndex]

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
                        model: ["Aluminium", "Ciemny tytan", "Miedź", "Szczotkowane złoto",
                                "Szczotkowane srebro", "Szmaragd", "Diament", "Rubin",
                                "Bursztyn", "Sznury lniane", "Matowe mrożone szkło"]
                    }
                    Param { id: grain; label: "Intensywność faktury"; to: 2; value: 1.0 }
                    Param { id: disorder; label: "Chaos / skala faktury"; value: 0.65 }
                    Param { id: curve; label: "Wypukłość"; value: 0.82 }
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

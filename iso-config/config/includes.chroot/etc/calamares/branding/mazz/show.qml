import QtQuick 2.0
import calamares.slideshow 1.0

Presentation {
    id: presentation

    Slide {
        Rectangle {
            anchors.fill: parent
            color: "#232629"
            Column {
                anchors.centerIn: parent
                spacing: 12
                Text {
                    anchors.horizontalCenter: parent.horizontalCenter
                    text: "MAZZ OS"
                    color: "#EFF0F1"
                    font.pixelSize: 28
                    font.bold: true
                }
                Text {
                    anchors.horizontalCenter: parent.horizontalCenter
                    text: "Installation du socle système (Btrfs, ZRAM, Snapper)..."
                    color: "#BDC3C7"
                    font.pixelSize: 14
                }
            }
        }
    }
}

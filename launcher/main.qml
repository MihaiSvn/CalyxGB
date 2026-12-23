import QtQuick

Window {
    width: 800
    height: 480
    visible: true
    color: "#0E1210"
    title: "CalyxGB"

    Rectangle{
        id: header
        height: 40
        color: "#0A0D0B"

        anchors.top: parent.top
        anchors.left: parent.left
        anchors.right: parent.right

        Text{
            text: "CalyxGB"
            color: "#4ADE80"
            font.pixelSize: 18
            font.bold: true

            anchors.left: parent.left
            anchors.leftMargin: 16
            anchors.verticalCenter: parent.verticalCenter
        }
    }

    Rectangle{
        id:footer
        height: 36
        color: "#0A0D0B"
        anchors.bottom: parent.bottom
        anchors.left: parent.left
        anchors.right: parent.right

        Row{
            anchors.left: parent.left
            anchors.leftMargin: 16
            anchors.verticalCenter: parent.verticalCenter
            spacing: 20

            Text {
                text: "[A] Play"
                color: "#D1D5DB"
                font.pixelSize: 13
            }

            Text {
                text: "[B] Back"
                color: "#D1D5DB"
                font.pixelSize: 13
            }

            Text {
                text: "[Select] Tech Info"
                color: "#D1D5DB"
                font.pixelSize: 13
            }

            Text {
                text: "[Start] Menu"
                color: "#D1D5DB"
                font.pixelSize: 13
            }
        }
    }

    Rectangle{
        color: "transparent"
        anchors.top: header.bottom
        anchors.bottom: footer.top
        anchors.left: parent.left
        anchors.right: parent.right

        Rectangle{
            width: 220
            height: 270
            radius: 12
            color: "#1E3A5F"
            border.color: "#4ADE80"
            border.width: 3
            anchors.centerIn: parent

            Rectangle{
                height: 60
                radius: 10
                color: "#CC0E1210"
                anchors.left: parent.left
                anchors.right: parent.right
                anchors.bottom: parent.bottom

                Column {
                    anchors.left: parent.left
                    anchors.leftMargin: 12
                    anchors.verticalCenter: parent.verticalCenter
                    spacing: 2

                    Text {
                        text: "Pokémon Crystal"
                        color: "#FFFFFF"
                        font.pixelSize: 15
                        font.bold: true
                    }

                    Text {
                        text: "14.5 hrs played"
                        color: "#4ADE80"
                        font.pixelSize: 12
                    }
                }
            }
        }
    }
}
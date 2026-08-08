let currentChatId = null;


// ==========================
// PAGE LOAD
// ==========================

window.onload = function(){

    loadHistory();


    document
    .getElementById("message")
    .addEventListener("keypress", function(event){

        if(event.key === "Enter"){

            sendMessage();

        }

    });

};




// ==========================
// LOAD HISTORY
// ==========================

function loadHistory(){

    let historyList =
    document.getElementById("history-list");


    historyList.innerHTML = "";


    fetch("/history")

    .then(response => response.json())

    .then(data => {


        data.forEach(chat => {


            let item =
            document.createElement("div");


            item.className =
            "history-item";


            item.innerHTML = `

                <div class="chat-title">
                    ${chat.title}
                </div>


                <div class="history-buttons">

                    <button onclick="openChat(${chat.id})">
                        👁 View
                    </button>


                    <button onclick="deleteChat(${chat.id})">
                        🗑 Delete
                    </button>

                </div>

            `;


            historyList.appendChild(item);


        });


    })

    .catch(error=>{

        console.log(
            "History Error:",
            error
        );

    });

}





// ==========================
// SEND MESSAGE
// ==========================

function sendMessage(){


    let input =
    document.getElementById("message");


    let text =
    input.value.trim();



    if(text === ""){

        return;

    }



    addMessage(
        text,
        "user-message"
    );


    input.value = "";



    fetch("/chat",{

        method:"POST",

        headers:{

            "Content-Type":"application/json"

        },


        body:JSON.stringify({

            message:text,

            chat_id:currentChatId

        })

    })


    .then(response => {

        console.log(
            "Response status:",
            response.status
        );


        return response.json();

    })


    .then(data => {


        console.log(
            "Server data:",
            data
        );



        if(data.chat_id){

            currentChatId =
            data.chat_id;

        }



        addMessage(

            data.reply,

            "bot-message"

        );



        loadHistory();


    })


    .catch(error=>{


        console.log(
            "Chat Error:",
            error
        );


        addMessage(

            "Something went wrong",

            "bot-message"

        );


    });



}







// ==========================
// ADD MESSAGE
// ==========================

function addMessage(text,type){


    let chatBox =
    document.getElementById("chat-box");



    let message =
    document.createElement("div");



    message.classList.add(

        "message",

        type

    );



    message.innerHTML =
    escapeHTML(text);



    chatBox.appendChild(message);



    chatBox.scrollTop =
    chatBox.scrollHeight;


}







// ==========================
// OPEN CHAT
// ==========================

function openChat(id){


    currentChatId=id;


    let chatBox =
    document.getElementById("chat-box");


    chatBox.innerHTML="";



    fetch("/load_chat/"+id)


    .then(response=>response.json())


    .then(data=>{


        data.forEach(chat=>{


            if(chat.role==="user"){


                addMessage(

                    chat.message,

                    "user-message"

                );


            }

            else{


                addMessage(

                    chat.message,

                    "bot-message"

                );


            }


        });


    })


    .catch(error=>{

        console.log(
            "Open Error:",
            error
        );

    });



}







// ==========================
// DELETE CHAT
// ==========================

function deleteChat(id){


    if(!confirm("Delete this chat?")){

        return;

    }



    fetch("/delete_chat/"+id,{

        method:"DELETE"

    })


    .then(response=>response.json())


    .then(data=>{


        loadHistory();



        if(currentChatId===id){


            currentChatId=null;


            document
            .getElementById("chat-box")
            .innerHTML=`

            <div class="message bot-message">

            Hello 👋 How can I help you?

            </div>

            `;

        }


    });


}








// ==========================
// NEW CHAT
// ==========================

function newChat(){


    currentChatId=null;


    document
    .getElementById("chat-box")
    .innerHTML=`

    <div class="message bot-message">

    Hello 👋 How can I help you?

    </div>

    `;


}







// ==========================
// ESCAPE HTML
// ==========================

function escapeHTML(text){


    if(!text){

        return "";

    }


    return text

    .replace(/&/g,"&amp;")

    .replace(/</g,"&lt;")

    .replace(/>/g,"&gt;")

    .replace(/"/g,"&quot;")

    .replace(/'/g,"&#039;");


}
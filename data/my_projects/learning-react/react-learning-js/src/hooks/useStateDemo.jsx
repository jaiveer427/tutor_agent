import { useState } from "react";

const UseStateDemo = ({ lastName }) => {
    const [infoForm, setInfoForm] = useState({
        name: "",
        email: "",
        contact: ""
    }
    );

    const onChangeHandler = (e) => {
        const { name, value } = e.target;
        setInfoForm((prev) => ({
            ...prev, [name]: value
        }))
    }
    const handleSubmit = (e) => {
        e.preventDefault();
        console.log(infoForm);
    };


    return (
    <div style={{display:'flex'}}>
        <form style={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-start', justifyContent: 'center' ,flex:1,gap:"8px"}} >
            <label id="name">Name</label>
            <input name="name" type='text' onChange={onChangeHandler} value={infoForm.name} placeholder='Enter name' />
            <label id="email">Email</label>
            <input name="email" type='text' onChange={onChangeHandler} value={infoForm.email} placeholder='Enter Email' />
            <label id="contact">Contact No</label>
            <input name="contact" type='tel' onChange={onChangeHandler} value={infoForm.contact} placeholder='Enter Contact' />
            <button type="submit" onClick={handleSubmit}>Submit</button>
        </form>

        {infoForm.name && <p>Entered Name: {infoForm.name} {infoForm.name && lastName}</p>}
    </div>
    )
}
export default UseStateDemo;
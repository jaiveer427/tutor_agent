import { useContext } from "react";
import { useReducer } from "react";
import { AppContext } from "../AppContext";

const infoForm = {
    name: "",
    email: "",
    contact: ""
};


const reducer = (state, action) => {
    switch (action.type) {
        case 'UPDATE_FIELD':
            return {
                ...state,
                [action.field]: action.value
            };
        case 'RESET':
            return infoForm;
        default:
            return state;
    }
}



const UseReducerDemo = () => {
    const [state, dispatch] = useReducer(reducer, infoForm);
    console.log(JSON.stringify(state));
    const { user,setUser } = useContext(AppContext);
    console.log(user);

    const onChangeHandler = (e) => {
        setUser((prev) => ({...prev, name: "Jai"}));
        dispatch({
            type: 'UPDATE_FIELD',
            field: e.target.name,
            value: e.target.value
        });
    }

    const handleSubmit = (e) => {
        e.preventDefault();
        console.log(`Form submitted with data: ${JSON.stringify(state)}`);
        dispatch({ type: 'RESET' });
    }


    return <div style={{ display: 'flex' }}>
        <form style={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-start', justifyContent: 'center', flex: 1, gap: "8px" }} >
            <label id="name">Name</label>
            <input name="name" type='text' onChange={onChangeHandler} value={state.name} placeholder='Enter name' />
            <label id="email">Email</label>
            <input name="email" type='text' onChange={onChangeHandler} value={state.email} placeholder='Enter Email' />
            <label id="contact">Contact No</label>
            <input name="contact" type='tel' onChange={onChangeHandler} value={state.contact} placeholder='Enter Contact' />
            <button type="submit" onClick={handleSubmit}>Submit</button>
        </form>

        {infoForm.name && <p>Entered Name: {infoForm.name} {infoForm.name && lastName}</p>}
    </div>;
}
export default UseReducerDemo;


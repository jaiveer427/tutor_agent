import { useMemo } from 'react';
import { useState } from 'react';
import { createContext } from 'react';

export const AppContext = createContext();
export const AppProvider = ({ children }) => {
    const [user, setUser] = useState({ name: "Jai", age: 26 });
    const contextValue=useMemo(() => ({ user, setUser }), [user]);


    return (
        <AppContext.Provider value={contextValue} >
            {children}
        </AppContext.Provider >
    )
}
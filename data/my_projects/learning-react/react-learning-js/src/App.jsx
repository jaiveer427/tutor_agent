import './App.css'
import UseStateDemo from './hooks/useStateDemo';
import UseReducerDemo from './hooks/UseReducerDemo';
import { AppProvider } from './AppContext';


function App() {

  return (
    <AppProvider>
    <div>
      <h2>Hello</h2>
      {/* <UseStateDemo lastName="Sangwan"/> */}
      <UseReducerDemo />
    </div>
    </AppProvider>

  )
}

export default App

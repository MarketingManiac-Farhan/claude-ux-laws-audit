import { Button } from "./components/ui/button";
import { FormattedMessage } from "react-intl";
export function A({open}) {
  return (<div>
    {open ? <Button className="bg-blue-600">Yes</Button> : <Button className="bg-blue-600">No</Button>}
    <button className="h-8 min-h-11">ok</button>
    <button className="md:h-8 h-12">ok</button>
    <button aria-x="1"><FormattedMessage id="x"/></button>
  </div>);
}

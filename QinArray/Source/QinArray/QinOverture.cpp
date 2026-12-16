#include "QinMode.h"
// Development camera negative. Coordinates in metres. -QinMovie -QinNoText -QinOverture
void AQinMode::Overture(double t)
{
    static constexpr double marks[]={0.,5.,10.,15.,19.,23.,27.,31.5,37.};
    int shot=0;
    while(shot<7&&t>=marks[shot+1])++shot;
    const bool cut=CutIndex!=shot;
    CutIndex=shot;
    const double u=FMath::Clamp((t-marks[shot])/(marks[shot+1]-marks[shot]),0.,1.);
    const double k=u*(.80+.2*u*(3.-2.*u));
    const auto mix=[k](double a,double b){return FMath::Lerp(a,b,k);};
    const auto line=[k](FVector a,FVector b){return FMath::Lerp(a,b,k);};
    const auto arc=[k](FVector a,FVector c,FVector b){return a*((1.-k)*(1.-k))+c*(2.*k*(1.-k))+b*(k*k);};
    const auto aim=[&](FVector p,FVector a,double f,double stop=4.8){
        SetPose(FQinPose(p,a,float(f)),cut);
        SetFocus(float((p-a).Size()),float(stop));
    };
    const auto fly=[&](FVector p,double pitch,double yaw,double roll,double f){
        SetPose(FQinPose(p,FRotator(pitch,yaw,roll),float(f)),cut);
        SetFocus(0,5.6f);
    };
    switch(shot){
    case 0:
        fly(arc({5.,.18,.98},{29.,-.74,1.24},{111.,.68,14.7}),mix(5.,-12.),mix(-2.,4.),mix(-1.,1.4),mix(64.,78.));break;
    case 1:
        aim(arc({44.,-212.,11.},{139.,-82.,51.},{117.,68.,119.}),
            line({-132.,-14.,61.},{-127.,3.,56.}),mix(58.,63.));break;
    case 2:
        aim(arc({-170.,2.,122.},{-156.,-3.4,110.3},{-140.,-.19,109.49}),
            line({-138.,0.,106.1},{-128.9,.13,109.2}),mix(77.,56.));break;
    case 3:
        aim(arc({-130.38,.52,109.63},{-130.93,-.07,109.81},{-130.65,-1.32,109.82}),
            line({-129.,-.95,109.67},{-129.,-.76,109.67}),mix(41.,35.),3.4);break;
    case 4:
        aim(arc({-147.1,-6.87,109.35},{-148.49,-8.12,109.71},{-147.75,-10.15,110.4}),
            line({-143.7,-7.89,110.16},{-143.65,-7.54,110.14}),mix(58.,55.),2.1);break;
    case 5:
        aim(arc({-3.04,12.,1.25},{-2.43,22.,2.59},{-2.2,42.,4.4}),
            line({5.,18.,1.4},{6.,56.,1.91}),mix(50.,66.),4.2);break;
    case 6:
        fly(arc({-76.,-346.,42.},{263.,-263.,84.},{960.,139.,323.}),mix(-7.,-26.),mix(32.,-11.),mix(-3.,3.),mix(72.,63.));break;
    default:
        fly(arc({-133.8,.06,109.62},{-134.94,.18,109.51},{-136.5,.45,109.79}),
            mix(-7.7,-6.2),mix(2.,5.),0.,mix(66.,61.));break;
    }
    if(cut&&shot>0)Preroll=16;
    if(cut)UE_LOG(LogTemp,Display,TEXT("QIN_CUT overture %02d frame=%d"),shot,FilmFrame);
}
